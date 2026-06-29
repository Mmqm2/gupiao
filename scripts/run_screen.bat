@echo off
setlocal

docker build -t gupiao .
if errorlevel 1 exit /b %errorlevel%

docker run --rm gupiao --screen %*
