# Forwarder wrapper — allows running .\connect_mcp.ps1 directly from outer workspace folder without cd
& (Join-Path $PSScriptRoot "astrix-winre-skillpack\tools\connect_mcp.ps1") @args
exit $LASTEXITCODE
