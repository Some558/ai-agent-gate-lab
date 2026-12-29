using Microsoft.EntityFrameworkCore;

namespace FixRequestApi.Data;

public sealed class FixRequestDbContext(DbContextOptions<FixRequestDbContext> options)
    : DbContext(options), IFixRequestStore
{
    public DbSet<FixRequest> FixRequests => Set<FixRequest>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        var requests = modelBuilder.Entity<FixRequest>();
        requests.ToTable("FixRequests");
        requests.HasKey(row => row.Id);
        requests.Property(row => row.Id).ValueGeneratedOnAdd();
        requests.Property(row => row.RequestId).UseCollation("BINARY").IsRequired();
        requests.HasIndex(row => row.RequestId).IsUnique();
        requests.Property(row => row.TargetCommit).IsRequired();
        requests.Property(row => row.RuleId).IsRequired();
        requests.Property(row => row.Instruction).IsRequired();
    }

    public Task<FixRequest?> FindAsync(string requestId, CancellationToken cancellationToken) =>
        FixRequests.AsNoTracking().SingleOrDefaultAsync(row => row.RequestId == requestId, cancellationToken);

    public async Task InsertAsync(FixRequest request, CancellationToken cancellationToken)
    {
        FixRequests.Add(request);
        await SaveChangesAsync(cancellationToken);
    }
}
