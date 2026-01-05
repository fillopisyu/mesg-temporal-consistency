# MESG Demo Arayüzü Başlatma Scripti
Write-Host "====================================" -ForegroundColor Cyan
Write-Host "  MESG Demo Arayüzü Başlatılıyor" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""

# Virtual environment kontrol
if (Test-Path "venv\Scripts\Activate.ps1") {
    Write-Host "Virtual environment aktif ediliyor..." -ForegroundColor Yellow
    & "venv\Scripts\Activate.ps1"
}

Write-Host "Streamlit başlatılıyor..." -ForegroundColor Green
Write-Host ""
Write-Host "Tarayıcıda açılacak: " -NoNewline
Write-Host "http://localhost:8501" -ForegroundColor Blue
Write-Host ""
Write-Host "Kapatmak için Ctrl+C basın" -ForegroundColor Red
Write-Host ""

# Streamlit başlat
streamlit run ui/app.py










