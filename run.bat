@echo off
cd /d "%~dp0"
if not exist venv\Scripts\activate.bat (
  echo L'installation n'a pas encore ete faite. Lancez d'abord install.bat
  pause
  exit /b 1
)
call venv\Scripts\activate.bat
echo Demarrage de l'application... le navigateur va s'ouvrir sur http://localhost:8501
echo Pour arreter : fermez cette fenetre ou appuyez sur Ctrl+C.
streamlit run app.py
pause
