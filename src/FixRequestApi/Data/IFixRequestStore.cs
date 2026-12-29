namespace FixRequestApi.Data;

public interface IFixRequestStore
{
    Task<FixRequest?> FindAsync(string requestId, CancellationToken cancellationToken);
    Task InsertAsync(FixRequest request, CancellationToken cancellationToken);
}
