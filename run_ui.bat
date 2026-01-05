@echo off
echo ====================================
echo   MESG Demo Arayuzu Baslatiliyor
echo ====================================
echo.

REM Virtual environment aktif et (eger varsa)
if exist venv\Scripts\activate.bat (
    echo Virtual environment aktif ediliyor...
    call venv\Scripts\activate.bat
)

echo Streamlit baslatiliyor...
echo.
echo Tarayicida acilacak: http://localhost:8501
echo.
echo Kapatmak icin Ctrl+C basilin
echo.

streamlit run ui/app.py

pause










