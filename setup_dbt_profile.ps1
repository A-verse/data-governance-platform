$dbtDir = Join-Path $env:USERPROFILE ".dbt"
New-Item -ItemType Directory -Force -Path $dbtDir | Out-Null
Copy-Item ".\dbt_project\profiles.yml.example" (Join-Path $dbtDir "profiles.yml") -Force
Write-Host "dbt profile copied. If running from another directory, adjust the DuckDB path in profiles.yml."
