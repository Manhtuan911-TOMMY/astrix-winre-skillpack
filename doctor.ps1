# Forwarder wrapper — allows running .\doctor.ps1 directly from outer workspace folder without cd
& (Join-Path $PSScriptRoot "astrix-winre-skillpack\tools\doctor.ps1") @args
exit $LASTEXITCODE
