# Forwarder wrapper — allows running .\update.ps1 directly from outer workspace folder without cd
& (Join-Path $PSScriptRoot "astrix-winre-skillpack\tools\update.ps1") @args
exit $LASTEXITCODE
