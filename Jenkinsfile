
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
            $taskName = "MiniATE-MCP-Inspector"
            $port = 6274

            Write-Host "Checking MCP Inspector..."

            $listener = Get-NetTCPConnection `
                -LocalPort $port `
                -State Listen `
                -ErrorAction SilentlyContinue

            if (-not $listener) {

                Write-Host "Starting Windows Scheduled Task..."

                Start-ScheduledTask -TaskName $taskName

                $ready = $false

                for ($i = 0; $i -lt 45; $i++) {

                    Start-Sleep -Seconds 1

                    $listener = Get-NetTCPConnection `
                        -LocalPort $port `
                        -State Listen `
                        -ErrorAction SilentlyContinue

                    if ($listener) {
                        $ready = $true
                        break
                    }
                }

                if (-not $ready) {
                    throw "MCP Inspector failed to start."
                }
            }

            Write-Host "MCP Inspector is running independently."
            Write-Host "URL: http://127.0.0.1:6274"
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
