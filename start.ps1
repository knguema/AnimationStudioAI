Set-Location $PSScriptRoot

$python = Join-Path $PSScriptRoot "venv\Scripts\python.exe"

Start-Process -FilePath $python `
    -ArgumentList "-m", "uvicorn", "main:app", "--reload" `
    -WorkingDirectory $PSScriptRoot

Start-Process -FilePath $python `
    -ArgumentList "worker.py" `
    -WorkingDirectory $PSScriptRoot

Start-Sleep -Seconds 3

Start-Process "http://127.0.0.1:8000/"
