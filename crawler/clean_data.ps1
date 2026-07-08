# PySpark 数据清洗启动脚本

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "  PySpark 数据清洗工具" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# 检查Python是否安装
try {
    $pythonVersion = python --version 2>&1
    Write-Host "检测到: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "Error: Python is not installed" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# 安装依赖
Write-Host "`n正在安装依赖..." -ForegroundColor Yellow
pip install -r requirements_pyspark.txt

# 下载MySQL JDBC驱动
if (-not (Test-Path "mysql-connector-j-8.0.33.jar")) {
    Write-Host "`n正在下载MySQL JDBC驱动..." -ForegroundColor Yellow
    pip install mysql-connector-j
    
    # 查找并复制JAR文件
    $jars = Get-ChildItem -Path $env:USERPROFILE -Filter "mysql*.jar" -Recurse -ErrorAction SilentlyContinue
    if ($jars) {
        Copy-Item $jars[0].FullName "mysql-connector-j-8.0.33.jar"
        Write-Host "JDBC驱动已复制" -ForegroundColor Green
    }
}

Write-Host "`n正在启动数据清洗..." -ForegroundColor Yellow
python clean_data.py

Read-Host "`n按Enter键退出"
