namespace FixRequestApi.Data;

public sealed class FixRequest
{
    public long Id { get; set; }
    public required string RequestId { get; init; }
    public required string TargetCommit { get; init; }
    public required string RuleId { get; init; }
    public required string Instruction { get; init; }
}
