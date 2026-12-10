# Requires Docker Desktop to be running. Run from any PowerShell location:
# .\scripts\test_persistence.ps1

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path

function Wait-ForService {
    param([string]$Url, [string]$Name)

    for ($attempt = 1; $attempt -le 15; $attempt++) {
        try {
            $response = Invoke-RestMethod -Uri $Url -Method Get
            if ($response.status -eq "ok") {
                return
            }
        }
        catch {
            Start-Sleep -Seconds 1
        }
    }
    throw "$Name did not respond at $Url"
}

Push-Location $projectRoot
try {
    docker compose up --build --detach
    Wait-ForService "http://localhost:8000/health" "todo_app"
    Wait-ForService "http://localhost:8001/health" "shorturl_app"

    $todo = Invoke-RestMethod -Uri "http://localhost:8000/items" -Method Post `
        -ContentType "application/json" `
        -Body '{"title":"Persistence check","description":"This record must survive a restart"}'

    $link = Invoke-RestMethod -Uri "http://localhost:8001/shorten" -Method Post `
        -ContentType "application/json" `
        -Body '{"url":"https://example.com/persistence-check"}'

    docker compose restart
    Wait-ForService "http://localhost:8000/health" "todo_app after restart"
    Wait-ForService "http://localhost:8001/health" "shorturl_app after restart"

    $savedTodo = Invoke-RestMethod -Uri "http://localhost:8000/items/$($todo.id)" -Method Get
    $savedLink = Invoke-RestMethod -Uri "http://localhost:8001/stats/$($link.short_id)" -Method Get

    if ($savedTodo.id -ne $todo.id -or $savedLink.short_id -ne $link.short_id) {
        throw "Data was not preserved after the restart."
    }

    Write-Host "Success: both SQLite records survived the container restart." -ForegroundColor Green
    Write-Host "To stop containers while keeping named volumes: docker compose down"
}
finally {
    Pop-Location
}
