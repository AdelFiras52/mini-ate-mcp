
pipeline {
    agent {
        label 'windows-node'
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
                    $inspectorPort = 6274
                    $workspace = $env:WORKSPACE

                    $stdoutLog = Join-Path $workspace "inspector.log"
                    $stderrLog = Join-Path $workspace "inspector-error.log"

                    Write-Host "Checking MCP Inspector..."

                    $listener = Get-NetTCPConnection `
                        -LocalPort $inspectorPort `
                        -State Listen `
                        -ErrorAction SilentlyContinue

                    if (-not $listener) {

                        Write-Host "Starting MCP Inspector..."

                        $command = 'npx --yes @modelcontextprotocol/inspector@2.5.0 docker run -i --rm mini-ate-mcp:latest'

                        $escapedCommand = $command.Replace('"', '""')

                        $arguments = "/c start `"`" /min cmd.exe /c `"$escapedCommand 1> `"$stdoutLog`" 2> `"$stderrLog`"`""

                        Start-Process `
                            -FilePath "cmd.exe" `
                            -ArgumentList $arguments `
                            -WorkingDirectory $workspace `
                            -WindowStyle Hidden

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

                        Write-Host "MCP Inspector started successfully."
                    }
                    else {
                        Write-Host "MCP Inspector is already running."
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
                             artifacts: 'reports/pytest-results.xml,inspector.log,inspector-error.log'
        }

        success {
            echo 'Mini ATE MCP Pipeline completed successfully!'
        }

        failure {
            echo 'Mini ATE MCP Pipeline failed. Check the logs.'
        }
    }
}
