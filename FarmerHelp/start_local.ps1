# One-command launcher for KrishiMitra AI (Laptop + Mobile LAN / USB Tethering)
$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Write-Host "=== KrishiMitra AI Local Launcher ===" -ForegroundColor Green

# 1. Check Ollama
try {
    $resp = Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -UseBasicParsing -TimeoutSec 3
    Write-Host "[OK] Ollama is running at http://localhost:11434" -ForegroundColor Green
} catch {
    Write-Host "[WARN] Ollama is not reachable at http://localhost:11434. Start Ollama first ('ollama serve')." -ForegroundColor Yellow
}

# 2. Show reachable IPv4 addresses for mobile / APK setup
Write-Host "`nReachable URLs for your mobile device:" -ForegroundColor Cyan
Get-NetIPAddress -AddressFamily IPv4 |
    Where-Object { $_.IPAddress -ne "127.0.0.1" -and $_.IPAddress -notlike "169.254.*" } |
    ForEach-Object {
        Write-Host ("  [{0}] Web: http://{1}:5173  |  API: http://{1}:8000" -f $_.InterfaceAlias, $_.IPAddress)
    }

# 3. Start Backend & Frontend in separate PowerShell windows
Write-Host "`nStarting FastAPI backend (0.0.0.0:8000) and Vite frontend (0.0.0.0:5173)..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$Root'; python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$Root\frontend'; npm run dev -- --host 0.0.0.0 --port 5173"
Write-Host "Done! Open http://127.0.0.1:5173 on your laptop." -ForegroundColor Green
