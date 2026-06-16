@echo off

REM Run PyInstaller to package the application
D:/node/.venv/Scripts/pyinstaller.exe --noconfirm --hidden-import="pandas._libs.tslibs.timedeltas" --hidden-import="pandas._libs.tslibs.nattype" app.py

REM Create directories in the dist folder
mkdir "D:/node/log_analyzer/dist/app/static" 2>nul
mkdir "D:/node/log_analyzer/dist/app/templates" 2>nul
mkdir "D:/node/log_analyzer/dist/app/uploads" 2>nul

REM Copy files to the dist folder
xcopy "D:/node/log_analyzer/static" "D:/node/log_analyzer/dist/app/static" /E /I /Y
xcopy "D:/node/log_analyzer/templates" "D:/node/log_analyzer/dist/app/templates" /E /I /Y
xcopy "D:/node/log_analyzer/uploads" "D:/node/log_analyzer/dist/app/uploads" /E /I /Y

echo Packaging completed successfully!
echo The application is available at: D:/node/log_analyzer/dist/app/app.exe
