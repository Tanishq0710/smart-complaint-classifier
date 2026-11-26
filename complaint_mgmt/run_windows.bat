@echo off
:: run_windows.bat — Start both Streamlit apps on Windows
:: Usage: double-click or run from the smart-complaint-classifier folder

echo.
echo =============================================
echo  Smart Complaint Management System
echo  Starting Customer Portal  (port 8501)
echo  Starting Staff Dashboard  (port 8502)
echo =============================================
echo.

:: Activate venv
call "%~dp0..\venv\Scripts\activate.bat"

:: Launch customer app in a new window
start "Customer Portal" cmd /k "streamlit run %~dp0customer_app.py --server.port 8501 --server.headless true"

:: Launch staff dashboard in a new window
start "Staff Dashboard" cmd /k "streamlit run %~dp0staff_app.py --server.port 8502 --server.headless true"

echo.
echo Customer Portal : http://localhost:8501
echo Staff Dashboard : http://localhost:8502
echo.
echo Both windows should open in your browser automatically.
echo Close this window or press CTRL+C to stop.
pause
