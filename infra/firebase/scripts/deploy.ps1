Param(
  [Parameter(Mandatory=$true)][string]$ProjectId
)

$ErrorActionPreference = 'Stop'
Write-Host "==> Deploying Firestore rules and indexes to $ProjectId"

firebase deploy --only firestore --project $ProjectId --non-interactive

Write-Host "==> Deploy complete"


