using FixRequestApi.Contracts;
using FixRequestApi.Data;

namespace FixRequestApi.Services;

public enum RegistrationStatus { Invalid, Created, Replay, Conflict }

public sealed record RegistrationResult(RegistrationStatus Status, FixRequestResponse? Response = null);

public sealed class FixRequestService(IFixRequestStore store)
{
    public async Task<RegistrationResult> RegisterAsync(CreateFixRequest? input, CancellationToken cancellationToken = default)
    {
        if (input is null ||
            string.IsNullOrWhiteSpace(input.RequestId) ||
            string.IsNullOrWhiteSpace(input.TargetCommit) ||
            string.IsNullOrWhiteSpace(input.RuleId) ||
            string.IsNullOrWhiteSpace(input.Instruction))
        {
            return new(RegistrationStatus.Invalid);
        }

        var existing = await store.FindAsync(input.RequestId, cancellationToken);
        if (existing is not null)
        {
            var identical = string.Equals(existing.TargetCommit, input.TargetCommit, StringComparison.Ordinal)
                && string.Equals(existing.RuleId, input.RuleId, StringComparison.Ordinal)
                && string.Equals(existing.Instruction, input.Instruction, StringComparison.Ordinal);
            return identical
                ? new(RegistrationStatus.Replay, ToResponse(existing))
                : new(RegistrationStatus.Conflict);
        }

        var row = new FixRequest
        {
            RequestId = input.RequestId,
            TargetCommit = input.TargetCommit,
            RuleId = input.RuleId,
            Instruction = input.Instruction
        };
        await store.InsertAsync(row, cancellationToken);
        return new(RegistrationStatus.Created, ToResponse(row));
    }

    private static FixRequestResponse ToResponse(FixRequest row) =>
        new(row.Id, row.RequestId, row.TargetCommit, row.RuleId, row.Instruction);
}
