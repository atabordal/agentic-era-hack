Param(
  [Parameter(Mandatory=$true)][string]$ProjectId,
  [Parameter(Mandatory=$false)][string]$CredentialsPath = "../../backend/credentials/service-key.json"
)

$ErrorActionPreference = 'Stop'

Write-Host "==> Preparing Python venv for seeding"
$venvPath = Join-Path $PSScriptRoot ".venv"
python -m venv $venvPath

& "$venvPath\Scripts\pip.exe" install --upgrade pip | Out-Null
& "$venvPath\Scripts\pip.exe" install -r (Join-Path $PSScriptRoot "..\requirements.txt")

$seedPy = Join-Path $PSScriptRoot "seed.py"

Write-Host "==> Seeding Firestore"
& "$venvPath\Scripts\python.exe" $seedPy --project $ProjectId --credentials $CredentialsPath

Write-Host "==> Seeding complete"


