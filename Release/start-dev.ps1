param(
    [switch]$NoBrowser
)

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$backendPath = Join-Path $projectRoot 'Source\backend'
$frontendPath = Join-Path $projectRoot 'Source\frontend'
$pythonPath = Join-Path $backendPath '.venv\Scripts\python.exe'
$frontendUrl = 'http://127.0.0.1:5173'
$healthUrl = 'http://127.0.0.1:8000/api/health'

foreach ($port in @(8000, 5173)) {
    if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) {
        throw "Port $port is in use. Close the existing server before starting ExamGraph."
    }
}

$backend = Start-Process -FilePath $pythonPath `
    -ArgumentList '-m', 'uvicorn', 'app.main:app', '--host', '127.0.0.1', '--port', '8000' `
    -WorkingDirectory $backendPath -PassThru -WindowStyle Hidden
$browserJob = $null

try {
    $ready = $false
    for ($attempt = 0; $attempt -lt 30; $attempt++) {
        if ($backend.HasExited) { throw 'Backend exited. Check installed dependencies.' }
        try {
            $health = Invoke-RestMethod $healthUrl -TimeoutSec 1
            if ($health.service -eq 'ExamGraph API') { $ready = $true; break }
        } catch {
            Start-Sleep -Milliseconds 500
        }
    }
    if (-not $ready) { throw 'Backend did not become ready.' }

    Write-Host 'Backend API ready at http://127.0.0.1:8000 (Swagger: http://127.0.0.1:8000/docs).'
    if (-not $NoBrowser) {
        Write-Host "Starting Frontend... Browser will open $frontendUrl automatically once Vite is ready."
        $browserJob = Start-Job -ArgumentList $frontendUrl -ScriptBlock {
            param($url)
            for ($i = 0; $i -lt 60; $i++) {
                try {
                    $resp = Invoke-WebRequest -Uri $url -UseBasicParsing -TimeoutSec 1
                    if ($resp.StatusCode -ge 200 -and $resp.StatusCode -lt 500) {
                        Start-Process $url
                        break
                    }
                } catch {
                    Start-Sleep -Milliseconds 500
                }
            }
        }
    } else {
        Write-Host "Open $frontendUrl when Vite is ready."
    }
    Write-Host 'Press Ctrl+C to stop both Frontend and Backend.'

    Push-Location -LiteralPath $frontendPath
    try {
        # Mặc định tắt chế độ mock để Frontend nối thẳng Backend :8000 dù máy chưa có .env.local.
        if (-not $env:VITE_USE_MOCK) { $env:VITE_USE_MOCK = 'false' }
        & npm.cmd run dev
    } finally {
        Pop-Location
    }
} finally {
    if ($null -ne $browserJob) {
        Stop-Job -Job $browserJob -ErrorAction SilentlyContinue
        Remove-Job -Job $browserJob -Force -ErrorAction SilentlyContinue
    }
    if (-not $backend.HasExited) {
        # Dùng taskkill /T /F để diệt trọn cây tiến trình con python.exe của venv, tránh giữ cổng 8000.
        & taskkill /PID $backend.Id /T /F 2>$null | Out-Null
    }
}
