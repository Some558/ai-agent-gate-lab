namespace FixRequestApi.Contracts;

public sealed record FixRequestResponse(long Id, string RequestId, string TargetCommit, string RuleId, string Instruction);
