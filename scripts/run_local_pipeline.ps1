Write-Host "Setting Postgres environment variables..." -ForegroundColor Cyan
$env:POSTGRES_HOST="localhost"
$env:POSTGRES_PORT="5433"
$env:POSTGRES_DB="job_market"
$env:POSTGRES_USER="job_market_user"
$env:POSTGRES_PASSWORD="job_market_password"

Write-Host "Checking Docker containers..." -ForegroundColor Cyan
docker ps

if ($LASTEXITCODE -ne 0) {
    Write-Host "Docker is not running. Open Docker Desktop and try again." -ForegroundColor Red
    exit $LASTEXITCODE
}

Write-Host "Starting Postgres with Docker Compose..." -ForegroundColor Cyan
docker compose up -d

if ($LASTEXITCODE -ne 0) {
    Write-Host "docker compose up failed." -ForegroundColor Red
    exit $LASTEXITCODE
}

Write-Host "Initializing Postgres schema..." -ForegroundColor Cyan
python -m scripts.init_postgres

if ($LASTEXITCODE -ne 0) {
    Write-Host "Postgres initialization failed." -ForegroundColor Red
    exit $LASTEXITCODE
}

Write-Host "Running ingestion pipeline..." -ForegroundColor Cyan
python -m ingestion.main

if ($LASTEXITCODE -ne 0) {
    Write-Host "Pipeline failed." -ForegroundColor Red
    exit $LASTEXITCODE
}

Write-Host "Running dbt build..." -ForegroundColor Cyan
Push-Location dbt
dbt build --profiles-dir .
$dbtExitCode = $LASTEXITCODE
Pop-Location

if ($dbtExitCode -ne 0) {
    Write-Host "dbt build failed." -ForegroundColor Red
    exit $dbtExitCode
}

Write-Host "Local pipeline completed successfully." -ForegroundColor Green