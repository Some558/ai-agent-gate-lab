using System.Text.Json;
using FixRequestApi.Contracts;
using FixRequestApi.Services;

namespace FixRequestApi;

internal static class FixRequestEndpoint
{
    public static async Task<IResult> PostAsync(HttpRequest request, FixRequestService service,
        CancellationToken cancellationToken)
    {
        if (!request.HasJsonContentType())
        {
            return InvalidRequest();
        }

        CreateFixRequest? input;
        try
        {
            input = await request.ReadFromJsonAsync<CreateFixRequest>(cancellationToken);
        }
        catch (JsonException)
        {
            return InvalidRequest();
        }

        var result = await service.RegisterAsync(input, cancellationToken);
        return result.Status switch
        {
            RegistrationStatus.Created => Results.Created((string?)null, result.Response),
            RegistrationStatus.Replay => Results.Ok(result.Response),
            RegistrationStatus.Conflict => Results.Conflict(new { code = "request_id_conflict" }),
            RegistrationStatus.Invalid => InvalidRequest(),
            _ => throw new InvalidOperationException()
        };
    }

    private static IResult InvalidRequest() => Results.BadRequest(new { code = "invalid_request" });
}
