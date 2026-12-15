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
                echo 'MCP Inspector: http://localhost:6274'
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true,
                  testResults: 'reports/pytest-results.xml'
            archiveArtifacts allowEmptyArchive: true,
                             artifacts: 'reports/pytest-results.xml'
        }
    }
}
