Param(
  [Parameter(Mandatory=$true)][string]$ProjectId,
  [Parameter(Mandatory=$false)][string]$Region = "us-central1",
  [Parameter(Mandatory=$false)][string]$CredentialsPath = "../../backend/credentials/service-key.json"
)

$ErrorActionPreference = 'Stop'

Write-Host "==> Using project: $ProjectId"
if (!(Test-Path $CredentialsPath)) {
  Write-Host "WARN: Service account key not found at $CredentialsPath. Seeding will rely on gcloud auth."
}

Write-Host "==> Ensuring gcloud is authenticated and project is set"
gcloud config set project $ProjectId | Out-Null

Write-Host "==> Enabling required APIs"
gcloud services enable firestore.googleapis.com firebaserules.googleapis.com firebase.googleapis.com --project $ProjectId | Out-Null

Write-Host "==> Adding Firebase to project (idempotent)"
firebase projects:addfirebase $ProjectId --non-interactive | Out-Null

Write-Host "==> Creating default Firestore database if missing"
try {
  gcloud firestore databases create --region=$Region --project $ProjectId --quiet | Out-Null
} catch {
  Write-Host "Note: Firestore database may already exist. Continuing..."
}

Write-Host "==> Writing .firebaserc"
$firebaserc = @{ projects = @{ default = $ProjectId } } | ConvertTo-Json -Depth 5
Set-Content -Path (Join-Path $PSScriptRoot "..\..\.firebaserc") -Value $firebaserc -Encoding UTF8

Write-Host "==> Firebase setup complete"


