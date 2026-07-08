@echo off
REM =====================================
REM   PySpark数据清洗 - 一键启动脚本
REM =====================================

echo.
echo ======================================
echo   PySpark 数据清洗工具
echo ======================================
echo.

cd /d "%~dp0"

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] Python未安装
    pause
    exit /b 1
)

echo [1/3] 正在下载MySQL JDBC驱动...
powershell -ExecutionPolicy Bypass -File download_jdbc.ps1
echo.

echo [2/3] 正在安装PySpark...
pip install pyspark
echo.

echo [3/3] 正在运行数据清洗...
python clean_data.py
echo.

pause
