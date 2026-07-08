@echo off
REM 数据清洗启动脚本

echo ======================================
echo   PySpark 数据清洗工具
echo ======================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed
    pause
    exit /b 1
)

REM 安装依赖
echo 正在安装依赖...
pip install -r requirements_pyspark.txt

REM 下载MySQL JDBC驱动
if not exist "mysql-connector-j-8.0.33.jar" (
    echo 正在下载MySQL JDBC驱动...
    pip install mysql-connector-j
    REM 查找并复制JAR文件
    for /r "%USERPROFILE%\AppData\Local\Packages\Python*" %%i in (mysql*.jar) do (
        copy "%%i" "mysql-connector-j-8.0.33.jar" >nul 2>&1
        goto :found
    )
    :found
)

echo.
echo 正在启动数据清洗...
python clean_data.py

pause
