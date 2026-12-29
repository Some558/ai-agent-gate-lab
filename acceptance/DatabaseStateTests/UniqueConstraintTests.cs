using Microsoft.Data.Sqlite;

namespace Acceptance;

public class UniqueConstraintTests
{
    [Fact]
    [Trait("Rule", "R-02")]
    [Trait("Case", "R02-03")]
    public async Task R02_03_SqliteRejectsDuplicateRequestId()
    {
        await using var api = new FixRequestApiFactory();
        using var client = api.CreateClient();
        var created = await FixRequestApiFactory.RegisterAsync(client, new Request());
        var before = await api.ReadAsync();
        Assert.Equal(created, Assert.Single(before));

        await using var connection = new SqliteConnection(api.ConnectionString);
        await connection.OpenAsync();
        await using var insert = connection.CreateCommand();
        insert.CommandText = """
            INSERT INTO FixRequests (RequestId, TargetCommit, RuleId, Instruction)
            VALUES ('FIX-001', 'different', 'R-04', 'different')
            """;

        var error = await Assert.ThrowsAsync<SqliteException>(() => insert.ExecuteNonQueryAsync());
        Assert.Equal(2067, error.SqliteExtendedErrorCode); // SQLITE_CONSTRAINT_UNIQUE
        Assert.Contains("FixRequests.RequestId", error.Message);
        Assert.Equal(before, await api.ReadAsync());
    }
}
