# Environment Check Script

Write-Host "======================================"
Write-Host "  PySpark Environment Check"
Write-Host "======================================"
Write-Host ""

$allPassed = $true

# 1. Check Python
Write-Host "[Check 1/4] Python..."
$pythonCmd = Get-Command python -ErrorAction SilentlyContinue
if ($pythonCmd) {
    $pythonVersion = python --version 2>&1
    Write-Host "  [OK] $pythonVersion"
} else {
    Write-Host "  [FAIL] Python not found"
    $allPassed = $false
}
Write-Host ""

# 2. Check Java
Write-Host "[Check 2/4] Java..."
$javaCmd = Get-Command java -ErrorAction SilentlyContinue
if ($javaCmd) {
    Write-Host "  [OK] Java found"
} else {
    Write-Host "  [FAIL] Java not found"
    Write-Host "    Download: https://adoptium.net/"
    $allPassed = $false
}
Write-Host ""

# 3. Check PySpark
Write-Host "[Check 3/4] PySpark..."
$sparkCheck = python -c "import pyspark" 2>&1
if ($LASTEXITCODE -eq 0) {
    $pysparkVersion = python -c "import pyspark; print(pyspark.__version__)" 2>&1
    Write-Host "  [OK] PySpark $pysparkVersion"
} else {
    Write-Host "  [FAIL] PySpark not installed"
    Write-Host "    Run: pip install pyspark"
    $allPassed = $false
}
Write-Host ""

# 4. Check JDBC Driver
Write-Host "[Check 4/4] MySQL JDBC Driver..."
$jdbcFile = "mysql-connector-j-8.0.33.jar"
if (Test-Path $jdbcFile) {
    $fileSize = [math]::Round((Get-Item $jdbcFile).Length / 1MB, 2)
    Write-Host "  [OK] $jdbcFile ($fileSize MB)"
} else {
    Write-Host "  [FAIL] $jdbcFile not found"
    Write-Host "    Run: powershell -File download_jdbc.ps1"
    $allPassed = $false
}
Write-Host ""

# Summary
Write-Host "======================================"
if ($allPassed) {
    Write-Host "  [OK] All checks passed!"
    Write-Host ""
    Write-Host "Run command:"
    Write-Host "  python clean_data.py"
} else {
    Write-Host "  [FAIL] Some checks failed. Please fix above issues."
}
Write-Host "======================================"
