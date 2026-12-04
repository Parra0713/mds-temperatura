# powershell -ExecutionPolicy Bypass -File scripts\ejecutar_windows.ps1

if (-not (Test-Path "config.py")) {
    Copy-Item "config.ejemplo.py" "config.py"
    Write-Host "config.py creado. Revise la clave de la base de datos." -ForegroundColor Yellow
}

if (-not (Test-Path ".venv")) {
    Write-Host "Creando el entorno virtual..." -ForegroundColor Cyan
    python -m venv .venv
}

Write-Host "Instalando dependencias..." -ForegroundColor Cyan
.\.venv\Scripts\python.exe -m pip install --quiet -r requirements-dev.txt

Write-Host "Corriendo las pruebas..." -ForegroundColor Cyan
.\.venv\Scripts\python.exe -m unittest discover -s tests

$env:MDS_SENSOR = "simulado"
Write-Host "Levantando el agente y el servidor..." -ForegroundColor Green
Start-Process -FilePath ".\.venv\Scripts\python.exe" -ArgumentList "agente.py"
Start-Process -FilePath ".\.venv\Scripts\python.exe" -ArgumentList "web\app.py"
Start-Sleep -Seconds 3
Start-Process "http://localhost:5000"
