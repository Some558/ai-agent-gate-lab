FROM mcr.microsoft.com/dotnet/sdk:10.0.405
RUN apt-get update && apt-get install -y --no-install-recommends git python3 ca-certificates \
    && rm -rf /var/lib/apt/lists/*
ENV DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1 TMPDIR=/work/tmp
RUN mkdir -p /work/tmp
WORKDIR /work
COPY replay.sh /usr/local/bin/replay
ENTRYPOINT ["bash", "/usr/local/bin/replay"]
