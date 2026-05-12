@echo off

echo Starting DevOps PZ1 project...

docker compose up -d --build

echo.
echo Containers are running.
echo API: http://localhost:5000
echo pgAdmin: http://localhost:5050
echo.

pause