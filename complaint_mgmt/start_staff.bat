@echo off
cd /d d:\smart-complaint-classifier\complaint_mgmt
call ..\venv\Scripts\activate.bat
streamlit run staff_app.py --server.port 8503 --server.address 0.0.0.0 --server.headless true
