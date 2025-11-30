@echo off
cd /d %~dp0
echo Starting GeoAI-Agents...
call .venv\Scripts\activate
streamlit run app.py
pause
