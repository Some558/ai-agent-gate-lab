using System.Net;
using System.Net.Http.Json;
using System.Text.Json;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.Data.Sqlite;

namespace Acceptance;

// Keep the wire contract and the database reader independent of the production DTOs and EF model.
internal sealed record Request(string RequestId = "FIX-001", string TargetCommit = "abc123",
    string RuleId = "R-03", string Instruction = "既存データを変更しないこと");

internal sealed class FixRequestApiFactory : WebApplicationFactory<Program>
{
    private readonly DirectoryInfo directory = Directory.CreateTempSubdirectory("fix-request-");

    public string ConnectionString => new SqliteConnectionStringBuilder
    {
        DataSource = Path.Combine(directory.FullName, "test.db"),
        Pooling = false
    }.ToString();

    protected override void ConfigureWebHost(IWebHostBuilder builder)
    {
        builder.UseSetting("ConnectionStrings:FixRequests", ConnectionString);
    }

    public Task<DatabaseSnapshot[]> ReadAsync() => DatabaseSnapshot.ReadAsync(ConnectionString);

    public static async Task<DatabaseSnapshot> RegisterAsync(HttpClient client, Request input)
    {
        using var response = await client.PostAsJsonAsync("/fix-requests", input);
        Assert.Equal(HttpStatusCode.Created, response.StatusCode);
        var row = await ReadResponseAsync(response);
        Assert.True(row.Id > 0);
        Assert.Equal(new DatabaseSnapshot(row.Id, input.RequestId, input.TargetCommit,
            input.RuleId, input.Instruction), row);
        return row;
    }

    public static async Task<DatabaseSnapshot> ReadResponseAsync(HttpResponseMessage response)
    {
        var json = await response.Content.ReadFromJsonAsync<JsonElement>();
        return new(json.GetProperty("id").GetInt64(), json.GetProperty("requestId").GetString()!,
            json.GetProperty("targetCommit").GetString()!, json.GetProperty("ruleId").GetString()!,
            json.GetProperty("instruction").GetString()!);
    }

    public static async Task CheckErrorAsync(HttpResponseMessage response, HttpStatusCode status, string code)
    {
        Assert.Equal(status, response.StatusCode);
        var error = await response.Content.ReadFromJsonAsync<JsonElement>();
        Assert.Equal(code, error.GetProperty("code").GetString());
    }

    public override async ValueTask DisposeAsync()
    {
        await base.DisposeAsync();
        directory.Delete(recursive: true);
    }
}
