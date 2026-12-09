$ErrorActionPreference = 'Stop'

$projectPath = Join-Path $PSScriptRoot 'student_information_system'
$pythonPath = Join-Path $PSScriptRoot 'venv\Scripts\python.exe'
$databaseNames = @('student_information_db', 'teacher_information_db')
if (-not (Test-Path $pythonPath)) {
    throw "Python environment not found at $pythonPath"
}

$psqlCommand = Get-Command psql -ErrorAction SilentlyContinue
if (-not $psqlCommand) {
    throw 'PostgreSQL command-line tools (psql) were not found on PATH.'
}

$securePassword = Read-Host -Prompt 'PostgreSQL password for postgres' -AsSecureString
$passwordPointer = [IntPtr]::Zero

try {
    $passwordPointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($securePassword)
    $env:DB_PASSWORD = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($passwordPointer)
    $env:PGPASSWORD = $env:DB_PASSWORD

    foreach ($databaseName in $databaseNames) {
        $databaseExists = & $psqlCommand.Source -X -h 127.0.0.1 -p 5432 -U postgres -d postgres -tAc "SELECT 1 FROM pg_database WHERE datname = '$databaseName';"
        if ($LASTEXITCODE -ne 0) {
            throw 'Could not connect to PostgreSQL. Check that the server is running and the password is correct.'
        }
        if (($databaseExists -join '').Trim() -ne '1') {
            & $psqlCommand.Source -X -h 127.0.0.1 -p 5432 -U postgres -d postgres -c "CREATE DATABASE $databaseName;"
            if ($LASTEXITCODE -ne 0) {
                throw "Could not create database $databaseName."
            }
        }
    }

    Push-Location $projectPath
    try {
        & $pythonPath manage.py migrate
        if ($LASTEXITCODE -ne 0) {
            throw 'Student database migrations failed.'
        }

        & $pythonPath manage.py migrate --database=teachers
        if ($LASTEXITCODE -ne 0) {
            throw 'Teacher database migrations failed.'
        }

        & $pythonPath manage.py runserver 127.0.0.1:8000
    }
    finally {
        Pop-Location
    }
}
finally {
    Remove-Item Env:\DB_PASSWORD -ErrorAction SilentlyContinue
    Remove-Item Env:\PGPASSWORD -ErrorAction SilentlyContinue
    if ($passwordPointer -ne [IntPtr]::Zero) {
        [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($passwordPointer)
    }
}
