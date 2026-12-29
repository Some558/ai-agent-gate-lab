using Microsoft.Data.Sqlite;

namespace Acceptance;

internal sealed record DatabaseSnapshot(long Id, string RequestId, string TargetCommit, string RuleId, string Instruction)
{
    public static async Task<DatabaseSnapshot[]> ReadAsync(string connectionString)
    {
        await using var connection = new SqliteConnection(connectionString);
        await connection.OpenAsync();
        await using var query = connection.CreateCommand();
        query.CommandText = """
            SELECT Id, RequestId, TargetCommit, RuleId, Instruction
            FROM FixRequests ORDER BY Id
            """;
        await using var rows = await query.ExecuteReaderAsync();
        var snapshot = new List<DatabaseSnapshot>();
        while (await rows.ReadAsync())
        {
            snapshot.Add(new(rows.GetInt64(0), rows.GetString(1), rows.GetString(2),
                rows.GetString(3), rows.GetString(4)));
        }

        return snapshot.ToArray();
    }
}
