@echo off
cd /d d:\smart-complaint-classifier\complaint_mgmt
call ..\venv\Scripts\activate.bat
streamlit run customer_app.py --server.port 8501 --server.address 0.0.0.0 --server.headless true
