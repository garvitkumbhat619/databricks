Write-Host "Creating virtual environment and installing dependencies..."
python -m venv .venv
if (Test-Path .venv\Scripts\Activate.ps1) {
    Write-Host "Activating virtual environment..."
    . .venv\Scripts\Activate.ps1
    pip install --upgrade pip
    pip install -r ..\requirements.txt
    Write-Host "Setup complete. Activate the environment with `. .venv\Scripts\Activate.ps1`."
} else {
    Write-Error "Virtual environment activation script not found. Ensure Python is installed and available." 
}
