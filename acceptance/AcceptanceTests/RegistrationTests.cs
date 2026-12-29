namespace Acceptance;

public class RegistrationTests
{
    [Fact]
    [Trait("Rule", "R-01")]
    [Trait("Case", "R01-01")]
    public async Task R01_01_CreateAndPersistAllFields()
    {
        await using var api = new FixRequestApiFactory();
        using var client = api.CreateClient();
        Assert.Empty(await api.ReadAsync());

        var created = await FixRequestApiFactory.RegisterAsync(client, new Request());

        Assert.Equal(created, Assert.Single(await api.ReadAsync()));
    }
}
