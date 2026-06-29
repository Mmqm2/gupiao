@echo off
setlocal

python -m pip install --upgrade pip
python -m pip install -r requirements-build.txt
pyinstaller --clean --onefile --name gupiao --paths src scripts\gupiao_cli.py

echo.
echo Build finished: dist\gupiao.exe
