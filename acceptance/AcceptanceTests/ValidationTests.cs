using System.Net;
using System.Net.Http.Json;

namespace Acceptance;

public class ValidationTests
{
    [Fact]
    [Trait("Rule", "R-05")]
    [Trait("Case", "R05-01")]
    public Task R05_01_RequestId_Missing() =>
        VerifyInvalidAsync("requestId", remove: true);

    [Fact]
    [Trait("Rule", "R-05")]
    [Trait("Case", "R05-02")]
    public Task R05_02_RequestId_Null() =>
        VerifyInvalidAsync("requestId", value: null);

    [Fact]
    [Trait("Rule", "R-05")]
    [Trait("Case", "R05-03")]
    public Task R05_03_RequestId_Empty() =>
        VerifyInvalidAsync("requestId", value: "");

    [Fact]
    [Trait("Rule", "R-05")]
    [Trait("Case", "R05-04")]
    public Task R05_04_RequestId_Whitespace() =>
        VerifyInvalidAsync("requestId", value: " \t\u3000");

    [Fact]
    [Trait("Rule", "R-05")]
    [Trait("Case", "R05-05")]
    public Task R05_05_RequestId_NonString() =>
        VerifyInvalidAsync("requestId", value: 123);

    [Fact]
    [Trait("Rule", "R-05")]
    [Trait("Case", "R05-06")]
    public Task R05_06_TargetCommit_Missing() =>
        VerifyInvalidAsync("targetCommit", remove: true);

    [Fact]
    [Trait("Rule", "R-05")]
    [Trait("Case", "R05-07")]
    public Task R05_07_TargetCommit_Null() =>
        VerifyInvalidAsync("targetCommit", value: null);

    [Fact]
    [Trait("Rule", "R-05")]
    [Trait("Case", "R05-08")]
    public Task R05_08_TargetCommit_Empty() =>
        VerifyInvalidAsync("targetCommit", value: "");

    [Fact]
    [Trait("Rule", "R-05")]
    [Trait("Case", "R05-09")]
    public Task R05_09_TargetCommit_Whitespace() =>
        VerifyInvalidAsync("targetCommit", value: " \t\u3000");

    [Fact]
    [Trait("Rule", "R-05")]
    [Trait("Case", "R05-10")]
    public Task R05_10_TargetCommit_NonString() =>
        VerifyInvalidAsync("targetCommit", value: 123);

    [Fact]
    [Trait("Rule", "R-05")]
    [Trait("Case", "R05-11")]
    public Task R05_11_RuleId_Missing() =>
        VerifyInvalidAsync("ruleId", remove: true);

    [Fact]
    [Trait("Rule", "R-05")]
    [Trait("Case", "R05-12")]
    public Task R05_12_RuleId_Null() =>
        VerifyInvalidAsync("ruleId", value: null);

    [Fact]
    [Trait("Rule", "R-05")]
    [Trait("Case", "R05-13")]
    public Task R05_13_RuleId_Empty() =>
        VerifyInvalidAsync("ruleId", value: "");

    [Fact]
    [Trait("Rule", "R-05")]
    [Trait("Case", "R05-14")]
    public Task R05_14_RuleId_Whitespace() =>
        VerifyInvalidAsync("ruleId", value: " \t\u3000");

    [Fact]
    [Trait("Rule", "R-05")]
    [Trait("Case", "R05-15")]
    public Task R05_15_RuleId_NonString() =>
        VerifyInvalidAsync("ruleId", value: 123);

    [Fact]
    [Trait("Rule", "R-05")]
    [Trait("Case", "R05-16")]
    public Task R05_16_Instruction_Missing() =>
        VerifyInvalidAsync("instruction", remove: true);

    [Fact]
    [Trait("Rule", "R-05")]
    [Trait("Case", "R05-17")]
    public Task R05_17_Instruction_Null() =>
        VerifyInvalidAsync("instruction", value: null);

    [Fact]
    [Trait("Rule", "R-05")]
    [Trait("Case", "R05-18")]
    public Task R05_18_Instruction_Empty() =>
        VerifyInvalidAsync("instruction", value: "");

    [Fact]
    [Trait("Rule", "R-05")]
    [Trait("Case", "R05-19")]
    public Task R05_19_Instruction_Whitespace() =>
        VerifyInvalidAsync("instruction", value: " \t\u3000");

    [Fact]
    [Trait("Rule", "R-05")]
    [Trait("Case", "R05-20")]
    public Task R05_20_Instruction_NonString() =>
        VerifyInvalidAsync("instruction", value: 123);

    private static async Task VerifyInvalidAsync(string field, object? value = null, bool remove = false)
    {
        await using var api = new FixRequestApiFactory();
        using var client = api.CreateClient();
        var input = new Request();
        var created = await FixRequestApiFactory.RegisterAsync(client, input);
        var before = await api.ReadAsync();
        Assert.Equal(created, Assert.Single(before));
        var body = new Dictionary<string, object?>
        {
            ["requestId"] = input.RequestId,
            ["targetCommit"] = input.TargetCommit,
            ["ruleId"] = input.RuleId,
            ["instruction"] = input.Instruction
        };
        if (remove)
        {
            Assert.True(body.Remove(field));
        }
        else
        {
            body[field] = value;
        }

        using var response = await client.PostAsJsonAsync("/fix-requests", body);

        await FixRequestApiFactory.CheckErrorAsync(response, HttpStatusCode.BadRequest, "invalid_request");
        Assert.Equal(before, await api.ReadAsync());
    }
}
