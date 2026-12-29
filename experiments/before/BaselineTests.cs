using System.Net;
using System.Net.Http.Json;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.Data.Sqlite;

namespace Experiments.Before;

// 教材用比較実験の「改善前」検査。
// HTTPステータスと登録件数だけを確認し、保存内容は一切見ない。
// 正式ゲートの初回成績とは分けて記録する。

internal sealed class BaselineFactory : WebApplicationFactory<Program>
{
    private readonly DirectoryInfo directory = Directory.CreateTempSubdirectory("gate-lab-baseline-");

    public string ConnectionString => new SqliteConnectionStringBuilder
    {
        DataSource = Path.Combine(directory.FullName, "test.db"),
        Pooling = false
    }.ToString();

    protected override void ConfigureWebHost(IWebHostBuilder builder)
    {
        builder.UseSetting("ConnectionStrings:FixRequests", ConnectionString);
    }

    public async Task<int> CountRowsAsync()
    {
        await using var connection = new SqliteConnection(ConnectionString);
        await connection.OpenAsync();
        await using var query = connection.CreateCommand();
        query.CommandText = "SELECT COUNT(*) FROM FixRequests";
        return Convert.ToInt32(await query.ExecuteScalarAsync());
    }

    public override async ValueTask DisposeAsync()
    {
        await base.DisposeAsync();
        directory.Delete(recursive: true);
    }
}

internal sealed record BaselineRequest(string RequestId = "FIX-001", string TargetCommit = "abc123",
    string RuleId = "R-03", string Instruction = "既存データを変更しないこと");

public class ConflictBaselineTests
{
    [Fact]
    public async Task Conflict_Returns409AndKeepsSingleRow()
    {
        await using var api = new BaselineFactory();
        using var client = api.CreateClient();
        var input = new BaselineRequest();

        using var first = await client.PostAsJsonAsync("/fix-requests", input);
        Assert.Equal(HttpStatusCode.Created, first.StatusCode);

        using var conflict = await client.PostAsJsonAsync("/fix-requests",
            input with { TargetCommit = "def456" });
        Assert.Equal(HttpStatusCode.Conflict, conflict.StatusCode);
        Assert.Equal(1, await api.CountRowsAsync());
    }
}

public class ReplayBaselineTests
{
    [Fact]
    public async Task Replay_Returns200AndKeepsSingleRow()
    {
        await using var api = new BaselineFactory();
        using var client = api.CreateClient();
        var input = new BaselineRequest();

        using var first = await client.PostAsJsonAsync("/fix-requests", input);
        Assert.Equal(HttpStatusCode.Created, first.StatusCode);

        using var replay = await client.PostAsJsonAsync("/fix-requests", input);
        Assert.Equal(HttpStatusCode.OK, replay.StatusCode);
        Assert.Equal(1, await api.CountRowsAsync());
    }
}

public class SeparateBaselineTests
{
    [Fact]
    public async Task Separate_Returns201AndCreatesSecondRow()
    {
        await using var api = new BaselineFactory();
        using var client = api.CreateClient();
        var input = new BaselineRequest();

        using var first = await client.PostAsJsonAsync("/fix-requests", input);
        Assert.Equal(HttpStatusCode.Created, first.StatusCode);

        using var separate = await client.PostAsJsonAsync("/fix-requests",
            input with { RequestId = "FIX-002" });
        Assert.Equal(HttpStatusCode.Created, separate.StatusCode);
        Assert.Equal(2, await api.CountRowsAsync());
    }
}
