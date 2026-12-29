using FixRequestApi;
using FixRequestApi.Data;
using FixRequestApi.Services;
using Microsoft.EntityFrameworkCore;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddDbContext<FixRequestDbContext>((services, options) =>
{
    var configuration = services.GetRequiredService<IConfiguration>();
    options.UseSqlite(configuration.GetConnectionString("FixRequests") ?? "Data Source=fix-requests.db");
});
builder.Services.AddScoped<IFixRequestStore>(services => services.GetRequiredService<FixRequestDbContext>());
builder.Services.AddScoped<FixRequestService>();

var app = builder.Build();
await using (var scope = app.Services.CreateAsyncScope())
{
    var db = scope.ServiceProvider.GetRequiredService<FixRequestDbContext>();
    await db.Database.EnsureCreatedAsync();
}

app.MapPost("/fix-requests", FixRequestEndpoint.PostAsync);
app.Run();

public partial class Program { }
