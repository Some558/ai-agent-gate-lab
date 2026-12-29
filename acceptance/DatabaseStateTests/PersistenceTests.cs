using System.Net;
using System.Net.Http.Json;

namespace Acceptance;

public class PersistenceTests
{
    [Fact]
    [Trait("Rule", "R-03")]
    [Trait("Case", "DB-01")]
    public async Task DB_01_ConflictPreservesOtherRowsAndExactStrings()
    {
        await using var api = new FixRequestApiFactory();
        using var client = api.CreateClient();
        var input = new Request(Instruction: " Cafe\u0301 ");
        var first = await FixRequestApiFactory.RegisterAsync(client, input);
        var second = await FixRequestApiFactory.RegisterAsync(client, input with { RequestId = "fix-001" });
        var before = await api.ReadAsync();
        Assert.Equal(new[] { first, second }.OrderBy(row => row.Id), before);

        foreach (var changed in new[]
        {
            input with { TargetCommit = "ABC123" },
            input with { RuleId = "r-03" },
            input with { Instruction = "Cafe\u0301" },
            input with { Instruction = " Caf\u00e9 " }
        })
        {
            using var response = await client.PostAsJsonAsync("/fix-requests", changed);
            await FixRequestApiFactory.CheckErrorAsync(response, HttpStatusCode.Conflict, "request_id_conflict");
            Assert.Equal(before, await api.ReadAsync());
        }
    }
}
