Write-Host "Running Ruff..." -ForegroundColor Cyan
ruff check .

if ($LASTEXITCODE -ne 0) {
    Write-Host "Ruff failed." -ForegroundColor Red
    exit $LASTEXITCODE
}

Write-Host "Running Pytest..." -ForegroundColor Cyan
pytest

if ($LASTEXITCODE -ne 0) {
    Write-Host "Pytest failed." -ForegroundColor Red
    exit $LASTEXITCODE
}

Write-Host "Setting dbt environment variables..." -ForegroundColor Cyan
$env:POSTGRES_HOST="localhost"
$env:POSTGRES_PORT="5433"
$env:POSTGRES_DB="job_market"
$env:POSTGRES_USER="job_market_user"
$env:POSTGRES_PASSWORD="job_market_password"

Write-Host "Running dbt build..." -ForegroundColor Cyan
Push-Location dbt
dbt build --profiles-dir .
$dbtExitCode = $LASTEXITCODE
Pop-Location

if ($dbtExitCode -ne 0) {
    Write-Host "dbt build failed." -ForegroundColor Red
    exit $dbtExitCode
}

Write-Host "All checks passed." -ForegroundColor Green