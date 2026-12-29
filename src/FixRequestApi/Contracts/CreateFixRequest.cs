namespace FixRequestApi.Contracts;

public sealed record CreateFixRequest(string? RequestId, string? TargetCommit, string? RuleId, string? Instruction);
