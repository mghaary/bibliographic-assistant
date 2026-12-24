@echo off
setlocal
cd /d "%~dp0"
echo ==============================================
echo  Installation - Assistant bibliographique
echo ==============================================
set PY=
where py >nul 2>nul
if %errorlevel%==0 set PY=py -3
if "%PY%"=="" (
  where python >nul 2>nul
  if %errorlevel%==0 set PY=python
)
if "%PY%"=="" goto nopython

if not exist venv (
  echo Creation de l'environnement virtuel...
  %PY% -m venv venv
  if errorlevel 1 goto error
)
call venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 goto error

if not exist .env copy .env.example .env >nul
if not exist data\pdfs mkdir data\pdfs
if not exist index mkdir index

echo.
echo Installation terminee avec succes.
echo.
echo ETAPE SUIVANTE : dans le fichier .env qui va s'ouvrir, collez votre cle
echo apres GROQ_API_KEY= puis enregistrez et fermez.
echo Ensuite, double-cliquez sur run.bat pour lancer l'application.
echo.
pause
notepad .env
exit /b 0

:nopython
echo.
echo Python est introuvable.
echo Installez Python 3.10 a 3.12 depuis https://www.python.org/downloads/
echo en cochant la case "Add python.exe to PATH", puis relancez install.bat.
pause
exit /b 1

:error
echo.
echo Une erreur est survenue pendant l'installation. Lisez le message ci-dessus
echo et consultez la section DEPANNAGE du fichier README.txt.
pause
exit /b 1
