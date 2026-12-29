using System.Net;
using System.Net.Http.Json;

namespace Acceptance;

public class ConflictTests
{
    [Fact]
    [Trait("Rule", "R-03")]
    [Trait("Case", "R03-01")]
    public Task R03_01_ChangedTargetCommit() => VerifyConflictAsync(new Request(TargetCommit: "def456"));

    [Fact]
    [Trait("Rule", "R-03")]
    [Trait("Case", "R03-02")]
    public Task R03_02_ChangedRuleId() => VerifyConflictAsync(new Request(RuleId: "R-04"));

    [Fact]
    [Trait("Rule", "R-03")]
    [Trait("Case", "R03-03")]
    public Task R03_03_ChangedInstruction() => VerifyConflictAsync(new Request(Instruction: "別の指示"));

    [Fact]
    [Trait("Rule", "R-03")]
    [Trait("Case", "R03-04")]
    public Task R03_04_ChangedAllContent() =>
        VerifyConflictAsync(new Request("FIX-001", "def456", "R-04", "別の指示"));

    private static async Task VerifyConflictAsync(Request conflict)
    {
        await using var api = new FixRequestApiFactory();
        using var client = api.CreateClient();
        var created = await FixRequestApiFactory.RegisterAsync(client, new Request());
        var before = await api.ReadAsync();
        Assert.Equal(created, Assert.Single(before));

        using var response = await client.PostAsJsonAsync("/fix-requests", conflict);

        await FixRequestApiFactory.CheckErrorAsync(response, HttpStatusCode.Conflict, "request_id_conflict");
        Assert.Equal(before, await api.ReadAsync());
    }
}
