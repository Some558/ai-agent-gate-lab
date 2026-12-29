namespace Acceptance;

public class SeparateRequestTests
{
    [Fact]
    [Trait("Rule", "R-04")]
    [Trait("Case", "R04-01")]
    public async Task R04_01_DifferentRequestIdCreatesSecondRow()
    {
        await using var api = new FixRequestApiFactory();
        using var client = api.CreateClient();
        var first = await FixRequestApiFactory.RegisterAsync(client, new Request());
        var second = await FixRequestApiFactory.RegisterAsync(client, new Request("FIX-002"));

        Assert.NotEqual(first.Id, second.Id);
        Assert.Equal(new[] { first, second }.OrderBy(row => row.Id), await api.ReadAsync());
    }
}
