
pipeline {
    agent { label 'windows-node' }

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
                        Write-Host "Using Docker image: mini-ate-mcp:latest"

                        if (-not (Get-Command npx -ErrorAction SilentlyContinue)) {
                            throw "npx is not installed or is not available in PATH."
                        }

                        $command = "npx --yes @modelcontextprotocol/inspector@2.5.0 docker run -i --rm mini-ate-mcp:latest"

                        Start-Process `
                            -FilePath $env:ComSpec `
                            -ArgumentList "/c $command" `
                            -WorkingDirectory $workspace `
                            -WindowStyle Hidden `
                            -RedirectStandardOutput $stdoutLog `
                            -RedirectStandardError $stderrLog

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
                            Write-Host "Inspector startup logs:"
                            Get-Content $stdoutLog -ErrorAction SilentlyContinue
                            Get-Content $stderrLog -ErrorAction SilentlyContinue

                            throw "MCP Inspector failed to start."
                        }
                    }
                    else {
                        Write-Host "MCP Inspector is already running."
                    }

                    Write-Host ""
                    Write-Host "=========================================="
                    Write-Host " MINI ATE MCP INSPECTOR"
                    Write-Host "=========================================="

                    $logs = ""

                    if (Test-Path $stdoutLog) {
                        $logs += Get-Content $stdoutLog -Raw
                    }

                    if (Test-Path $stderrLog) {
                        $logs += Get-Content $stderrLog -Raw
                    }

                    $url = [regex]::Match(
                        $logs,
                        'https?://(?:127\\.0\\.0\\.1|localhost):6274/\\?MCP_INSPECTOR_API_TOKEN=[^\\s]+'
                    )

                    if ($url.Success) {
                        Write-Host "Open this Inspector URL:"
                        Write-Host $url.Value
                    }
                    else {
                        Write-Host "Inspector is listening at:"
                        Write-Host "http://127.0.0.1:6274"
                        Write-Host "Check inspector.log for the authenticated URL."
                    }

                    Write-Host "=========================================="
                '''
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true,
                  testResults: 'reports/pytest-results.xml'

            archiveArtifacts allowEmptyArchive: true,
                             artifacts: 'reports/pytest-results.xml,inspector.log,inspector-error.log'
        }
    }
}
