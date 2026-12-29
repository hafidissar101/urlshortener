pipeline {
    agent any

    environment {
        SERVER = 'ubuntu@15.206.194.58'   // your AWS server; change if its IP changes
    }

    triggers {
        pollSCM('H/2 * * * *')         // look for new code on GitHub every 2 minutes
    }

    stages {
        stage('Test') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install -r requirements.txt
                    pytest
                '''
            }
        }

        stage('Build image') {
            steps {
                sh 'docker build -t urlshortener:${BUILD_NUMBER} .'
            }
        }

        stage('Deploy') {
            steps {
                sshagent(['aws-ssh']) {
                    sh '''
                        ssh -o StrictHostKeyChecking=accept-new $SERVER \
                          "cd urlshortener && git pull && sudo APP_VERSION=1.${BUILD_NUMBER} docker compose up -d --build"
                    '''
                }
            }
        }
    }
}
