
$ProjectDir = "C:\Users\Prakash\Desktop\atmosync1\atmosync_dbt"
$DbtExe = "C:\Users\Prakash\Desktop\atmosync1\.dbt-venv\Scripts\dbt.exe"

Set-Location $ProjectDir

& $DbtExe build --project-dir $ProjectDir

if ($LASTEXITCODE -eq 0) {
    Write-Host "AtmoSync dbt build completed successfully."
} else {
    Write-Host "AtmoSync dbt build failed. Check the logs."
    exit $LASTEXITCODE
}
