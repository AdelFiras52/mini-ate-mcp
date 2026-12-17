
pipeline {
    agent {
        label 'windows-node'
    }

    options {
        timestamps()
    }

    stages {

        stage('Checkout') {
            steps {
                echo 'Source code checked out from GitHub'
            }
        }

        stage('Setup Python') {
            steps {
                bat 'if not exist .venv python -m venv .venv'
                bat '.venv\\Scripts\\python.exe -m pip install -r requirements.txt'
            }
        }

        stage('Run Automated Tests') {
            steps {
                bat 'if not exist reports mkdir reports'
                bat '.venv\\Scripts\\python.exe -m pytest -v --junitxml=reports\\pytest-results.xml'
            }
        }

        stage('Build Docker Image') {
            steps {
                bat 'docker build -t mini-ate-mcp:%BUILD_NUMBER% .'
                bat 'docker tag mini-ate-mcp:%BUILD_NUMBER% mini-ate-mcp:latest'
            }
        }

        stage('MCP Inspector') {
            steps {
                powershell '''
                    $workspace = $env:WORKSPACE
                    $inspectorPort = 6274

                    $stdoutLog = Join-Path $workspace "inspector.log"
                    $stderrLog = Join-Path $workspace "inspector-error.log"
                    $launcher = Join-Path $workspace "start-inspector.cmd"

                    Write-Host "Checking MCP Inspector..."

                    $listener = Get-NetTCPConnection `
                        -LocalPort $inspectorPort `
                        -State Listen `
                        -ErrorAction SilentlyContinue

                    if ($listener) {
                        Write-Host "MCP Inspector is already running."
                    }
                    else {
                        Write-Host "Creating Inspector launcher..."

                        @"
@echo off
cd /d "$workspace"
set MCP_AUTO_OPEN_ENABLED=false
npx --yes @modelcontextprotocol/inspector@2.5.0 docker run -i --rm mini-ate-mcp:latest
"@ | Set-Content -Path $launcher -Encoding ASCII

                        Remove-Item $stdoutLog, $stderrLog `
                            -Force -ErrorAction SilentlyContinue

                        Write-Host "Starting MCP Inspector in background..."

                        $process = Start-Process `
                            -FilePath "cmd.exe" `
                            -ArgumentList "/c `"$launcher`"" `
                            -WorkingDirectory $workspace `
                            -WindowStyle Hidden `
                            -RedirectStandardOutput $stdoutLog `
                            -RedirectStandardError $stderrLog `
                            -PassThru

                        Write-Host "Launcher PID: $($process.Id)"

                        $ready = $false

                        for ($i = 0; $i -lt 45; $i++) {

                            $listener = Get-NetTCPConnection `
                                -LocalPort $inspectorPort `
                                -State Listen `
                                -ErrorAction SilentlyContinue

                            if ($listener) {
                                $ready = $true
                                break
                            }

                            Start-Sleep -Seconds 1
                        }

                        if (-not $ready) {
                            Write-Host "Inspector startup failed."

                            if (Test-Path $stdoutLog) {
                                Get-Content $stdoutLog
                            }

                            if (Test-Path $stderrLog) {
                                Get-Content $stderrLog
                            }

                            throw "MCP Inspector failed to start."
                        }

                        Write-Host "MCP Inspector is listening on port 6274."
                    }

                    Write-Host ""
                    Write-Host "=========================================="
                    Write-Host " MINI ATE MCP INSPECTOR"
                    Write-Host "=========================================="
                    Write-Host "URL: http://127.0.0.1:6274"
                    Write-Host "=========================================="
                '''
            }
        }
    }

    post {
        always {
            echo 'Executing post-build actions...'

            junit allowEmptyResults: true,
                  testResults: 'reports/pytest-results.xml'

            archiveArtifacts allowEmptyArchive: true,
                             artifacts: 'reports/pytest-results.xml,inspector-error.log'
        }

        success {
            echo 'Mini ATE MCP Pipeline completed successfully!'
        }

        failure {
            echo 'Mini ATE MCP Pipeline failed. Check the logs.'
        }
    }
}
