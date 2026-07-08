# MySQL JDBC Driver Download Script

Write-Host "======================================"
Write-Host "  MySQL JDBC Driver Download"
Write-Host "======================================"
Write-Host ""

$jdbc_url = "https://repo1.maven.org/maven2/com/mysql/mysql-connector-j/8.0.33/mysql-connector-j-8.0.33.jar"
$output_file = "mysql-connector-j-8.0.33.jar"

# Check if file already exists
if (Test-Path $output_file) {
    Write-Host "[OK] JDBC driver already exists: $output_file"
    $fileSize = [math]::Round((Get-Item $output_file).Length / 1MB, 2)
    Write-Host "  File size: $fileSize MB"
    Write-Host ""
    Write-Host "No need to download again"
    exit 0
}

Write-Host "Downloading MySQL JDBC driver..." -ForegroundColor Yellow
Write-Host "URL: $jdbc_url" -ForegroundColor Gray
Write-Host ""

try {
    # Download using WebClient
    $webClient = New-Object System.Net.WebClient
    $webClient.DownloadFile($jdbc_url, $output_file)
    
    # Verify download
    if (Test-Path $output_file) {
        $fileSize = [math]::Round((Get-Item $output_file).Length / 1MB, 2)
        Write-Host ""
        Write-Host "[OK] Download success!"
        Write-Host "  File: $output_file"
        Write-Host "  Size: $fileSize MB"
    } else {
        Write-Host "[FAIL] Download failed"
        exit 1
    }
} catch {
    Write-Host ""
    Write-Host "[FAIL] Download failed: $_"
    Write-Host ""
    Write-Host "Alternative: Manual download" -ForegroundColor Yellow
    Write-Host "1. Open browser:"
    Write-Host "   $jdbc_url" -ForegroundColor Cyan
    Write-Host "2. Save as: $output_file"
    Write-Host "3. Put in current directory: $(Get-Location)"
    exit 1
}

Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "  pip install pyspark"
Write-Host "  python clean_data.py"
