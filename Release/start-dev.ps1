$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$backendPath = Join-Path $projectRoot 'Source\backend'
$frontendPath = Join-Path $projectRoot 'Source\frontend'
$pythonPath = Join-Path $backendPath '.venv\Scripts\python.exe'
foreach ($port in @(8000, 5173)) {
    if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) {
        throw "Port $port is in use. Close the existing server before starting ExamGraph."
    }
}
$backend = Start-Process -FilePath $pythonPath -ArgumentList '-m', 'uvicorn', 'app.main:app', '--host', '127.0.0.1', '--port', '8000' -WorkingDirectory $backendPath -PassThru -WindowStyle Hidden
try {
    $ready = $false
    for ($attempt = 0; $attempt -lt 30; $attempt++) {
        if ($backend.HasExited) { throw 'Backend exited. Check installed dependencies.' }
        try {
            $health = Invoke-RestMethod 'http://127.0.0.1:8000/api/health' -TimeoutSec 1
            if ($health.service -eq 'ExamGraph API') { $ready = $true; break }
        } catch { Start-Sleep -Milliseconds 500 }
    }
    if (-not $ready) { throw 'Backend did not become ready.' }
    Write-Host 'Open http://127.0.0.1:5173 when Vite is ready. Press Ctrl+C to stop.'
    Push-Location -LiteralPath $frontendPath
    try { & npm.cmd run dev } finally { Pop-Location }
} finally {
    if (-not $backend.HasExited) { Stop-Process -Id $backend.Id }
}
