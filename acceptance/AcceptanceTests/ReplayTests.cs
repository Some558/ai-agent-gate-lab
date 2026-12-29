using System.Net;
using System.Net.Http.Json;

namespace Acceptance;

public class ReplayTests
{
    [Fact]
    [Trait("Rule", "R-02")]
    [Trait("Case", "R02-01")]
    public Task R02_01_SameRequestReturnsExistingRow() => VerifyReplayAsync(new Request());

    [Fact]
    [Trait("Rule", "R-02")]
    [Trait("Case", "R02-02")]
    public Task R02_02_ReorderedPropertiesReturnExistingRow()
    {
        var input = new Request();
        return VerifyReplayAsync(new { input.Instruction, input.RuleId, input.TargetCommit, input.RequestId });
    }

    private static async Task VerifyReplayAsync(object replay)
    {
        await using var api = new FixRequestApiFactory();
        using var client = api.CreateClient();
        var created = await FixRequestApiFactory.RegisterAsync(client, new Request());
        var before = await api.ReadAsync();
        Assert.Equal(created, Assert.Single(before));

        using var response = await client.PostAsJsonAsync("/fix-requests", replay);

        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        Assert.Equal(created, await FixRequestApiFactory.ReadResponseAsync(response));
        Assert.Equal(before, await api.ReadAsync());
    }
}
