# Forwarder wrapper — allows running .\install.ps1 directly from outer workspace folder without cd
& (Join-Path $PSScriptRoot "astrix-winre-skillpack\tools\install.ps1") @args
exit $LASTEXITCODE
