using FixRequestApi.Contracts;
using FixRequestApi.Data;
using FixRequestApi.Services;

namespace UnitTests;

public class FixRequestServiceTests
{
    private static readonly CreateFixRequest Input = new("FIX-001", "abc123", "R-03", " 指示 ");

    [Fact]
    public async Task InvalidInputStopsBeforeLookup()
    {
        var store = new RecordingStore();
        var service = new FixRequestService(store);
        foreach (var invalid in new[]
        {
            null, Input with { RequestId = null }, Input with { TargetCommit = "" },
            Input with { RuleId = "\t" }, Input with { Instruction = "　" }
        })
        {
            var result = await service.RegisterAsync(invalid);
            Assert.Equal(RegistrationStatus.Invalid, result.Status);
            Assert.Null(result.Response);
        }

        Assert.Equal(0, store.Lookups);
        Assert.Empty(store.Rows);
    }

    [Fact]
    public async Task NewRequestReturnsAssignedIdAndExactValues()
    {
        var store = new RecordingStore();
        var result = await new FixRequestService(store).RegisterAsync(Input);

        Assert.Equal(RegistrationStatus.Created, result.Status);
        Assert.Equal(new FixRequestResponse(1, "FIX-001", "abc123", "R-03", " 指示 "), result.Response);
        Assert.Single(store.Rows);
    }

    [Fact]
    public async Task ReplayReturnsOriginalIdWithoutAnotherWrite()
    {
        var store = new RecordingStore();
        var service = new FixRequestService(store);
        var first = await service.RegisterAsync(Input);
        var replay = await service.RegisterAsync(Input);

        Assert.Equal(RegistrationStatus.Replay, replay.Status);
        Assert.Equal(first.Response, replay.Response);
        Assert.Single(store.Rows);
    }

    [Fact]
    public async Task ContentComparisonIsOrdinalAndDoesNotTrimOrNormalize()
    {
        var store = new RecordingStore();
        var service = new FixRequestService(store);
        var original = Input with { Instruction = " é " };
        var first = await service.RegisterAsync(original);
        foreach (var changed in new[]
        {
            original with { TargetCommit = "ABC123" },
            original with { RuleId = "r-03" },
            original with { Instruction = "é" },
            original with { Instruction = " e\u0301 " }
        })
        {
            var result = await service.RegisterAsync(changed);
            Assert.Equal(RegistrationStatus.Conflict, result.Status);
            Assert.Null(result.Response);
        }

        Assert.Single(store.Rows);
        Assert.Equal(first.Response, (await service.RegisterAsync(original)).Response);
    }

    [Fact]
    public async Task DistinctRequestIdsAllowIdenticalContent()
    {
        var store = new RecordingStore();
        var service = new FixRequestService(store);
        var first = await service.RegisterAsync(Input);
        var second = await service.RegisterAsync(Input with { RequestId = "fix-001" });

        Assert.Equal(RegistrationStatus.Created, second.Status);
        Assert.NotEqual(first.Response!.Id, second.Response!.Id);
        Assert.Equal(2, store.Rows.Count);
    }

    private sealed class RecordingStore : IFixRequestStore
    {
        public List<FixRequest> Rows { get; } = [];
        public int Lookups { get; private set; }

        public Task<FixRequest?> FindAsync(string requestId, CancellationToken cancellationToken)
        {
            Lookups++;
            return Task.FromResult(Rows.SingleOrDefault(row => row.RequestId == requestId));
        }

        public Task InsertAsync(FixRequest request, CancellationToken cancellationToken)
        {
            request.Id = Rows.Count + 1;
            Rows.Add(request);
            return Task.CompletedTask;
        }
    }
}
