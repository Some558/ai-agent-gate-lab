using System.Net;
using System.Net.Http.Json;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.Data.Sqlite;

namespace Experiments.After;

// 教材用比較実験の「改善後」検査。
// 改善前の応答・件数チェックに加え、操作前後でデータベースの全行・全列を
// 新しい接続で読み直し、保存内容が期待どおりであることを比較する。

internal sealed record StoredRow(long Id, string RequestId, string TargetCommit, string RuleId, string Instruction);

internal sealed class SnapshotFactory : WebApplicationFactory<Program>
{
    private readonly DirectoryInfo directory = Directory.CreateTempSubdirectory("gate-lab-after-");

    public string ConnectionString => new SqliteConnectionStringBuilder
    {
        DataSource = Path.Combine(directory.FullName, "test.db"),
        Pooling = false
    }.ToString();

    protected override void ConfigureWebHost(IWebHostBuilder builder)
    {
        builder.UseSetting("ConnectionStrings:FixRequests", ConnectionString);
    }

    public async Task<StoredRow[]> ReadSnapshotAsync()
    {
        await using var connection = new SqliteConnection(ConnectionString);
        await connection.OpenAsync();
        await using var query = connection.CreateCommand();
        query.CommandText = """
            SELECT Id, RequestId, TargetCommit, RuleId, Instruction
            FROM FixRequests ORDER BY Id
            """;
        await using var rows = await query.ExecuteReaderAsync();
        var snapshot = new List<StoredRow>();
        while (await rows.ReadAsync())
        {
            snapshot.Add(new(rows.GetInt64(0), rows.GetString(1), rows.GetString(2),
                rows.GetString(3), rows.GetString(4)));
        }

        return snapshot.ToArray();
    }

    public override async ValueTask DisposeAsync()
    {
        await base.DisposeAsync();
        directory.Delete(recursive: true);
    }
}

internal sealed record SnapshotRequest(string RequestId = "FIX-001", string TargetCommit = "abc123",
    string RuleId = "R-03", string Instruction = "既存データを変更しないこと");

internal static class SnapshotAssert
{
    // 初回登録の保存内容そのものが入力と一致することを確認する。
    // 「操作前後の一致」だけでは、登録時点の破損を見逃すため。
    public static StoredRow[] Registered(SnapshotRequest input, StoredRow[] snapshot)
    {
        var row = Assert.Single(snapshot);
        Assert.True(row.Id > 0);
        Assert.Equal(input.RequestId, row.RequestId);
        Assert.Equal(input.TargetCommit, row.TargetCommit);
        Assert.Equal(input.RuleId, row.RuleId);
        Assert.Equal(input.Instruction, row.Instruction);
        return snapshot;
    }
}

public class ConflictSnapshotTests
{
    [Fact]
    public async Task Conflict_Returns409AndLeavesSnapshotUnchanged()
    {
        await using var api = new SnapshotFactory();
        using var client = api.CreateClient();
        var input = new SnapshotRequest();

        using var first = await client.PostAsJsonAsync("/fix-requests", input);
        Assert.Equal(HttpStatusCode.Created, first.StatusCode);
        var before = SnapshotAssert.Registered(input, await api.ReadSnapshotAsync());

        using var conflict = await client.PostAsJsonAsync("/fix-requests",
            input with { TargetCommit = "def456" });
        Assert.Equal(HttpStatusCode.Conflict, conflict.StatusCode);

        var after = await api.ReadSnapshotAsync();
        Assert.Equal(before.Length, after.Length);
        Assert.Equal(before, after);
    }
}

public class ReplaySnapshotTests
{
    [Fact]
    public async Task Replay_Returns200AndLeavesSnapshotUnchanged()
    {
        await using var api = new SnapshotFactory();
        using var client = api.CreateClient();
        var input = new SnapshotRequest();

        using var first = await client.PostAsJsonAsync("/fix-requests", input);
        Assert.Equal(HttpStatusCode.Created, first.StatusCode);
        var before = SnapshotAssert.Registered(input, await api.ReadSnapshotAsync());

        using var replay = await client.PostAsJsonAsync("/fix-requests", input);
        Assert.Equal(HttpStatusCode.OK, replay.StatusCode);

        var after = await api.ReadSnapshotAsync();
        Assert.Equal(before.Length, after.Length);
        Assert.Equal(before, after);
    }
}

public class SeparateSnapshotTests
{
    [Fact]
    public async Task Separate_Returns201AndAppendsExactRow()
    {
        await using var api = new SnapshotFactory();
        using var client = api.CreateClient();
        var input = new SnapshotRequest();

        using var first = await client.PostAsJsonAsync("/fix-requests", input);
        Assert.Equal(HttpStatusCode.Created, first.StatusCode);
        var before = SnapshotAssert.Registered(input, await api.ReadSnapshotAsync());

        var separateInput = input with { RequestId = "FIX-002" };
        using var separate = await client.PostAsJsonAsync("/fix-requests", separateInput);
        Assert.Equal(HttpStatusCode.Created, separate.StatusCode);

        // 位置や特定の Id 値には依存せず、集合として検証する：
        // 既存行がすべて不変に残り、入力どおりの新規行が1行だけ増えること。
        var after = await api.ReadSnapshotAsync();
        Assert.Equal(before.Length + 1, after.Length);
        foreach (var row in before)
        {
            Assert.Contains(row, after);
        }

        var appended = Assert.Single(after.Except(before));
        Assert.True(appended.Id > 0);
        Assert.DoesNotContain(appended.Id, before.Select(row => row.Id));
        Assert.Equal(separateInput.RequestId, appended.RequestId);
        Assert.Equal(separateInput.TargetCommit, appended.TargetCommit);
        Assert.Equal(separateInput.RuleId, appended.RuleId);
        Assert.Equal(separateInput.Instruction, appended.Instruction);
    }
}
