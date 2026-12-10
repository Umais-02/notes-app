pipeline {
    agent any

    environment {
        APP_IMAGE      = "notes-app:${BUILD_NUMBER}"
        TEST_IMAGE     = "notes-selenium:${BUILD_NUMBER}"
        NETWORK        = "notes-net"
        DB_CONTAINER   = "notes-db"
        APP_CONTAINER  = "notes-app"
        REPORT_DIR     = "test-reports"
        NOTIFY_EMAIL   = "m.umays.252@gmail.com"
    }

    triggers {
        githubPush()
    }

    stages {
        stage('Stage 1: Code Linting') {
            steps {
                git branch: 'main', url: 'https://github.com/Umais-02/notes-app.git'
                sh '''
                    docker run --rm -v "$PWD":/src -w /src python:3.11-slim \
                      sh -c "pip install -q flake8 && flake8 app/ selenium/ --tee --output-file=flake8-report.txt"
                '''
            }
            post {
                always {
                    archiveArtifacts artifacts: 'flake8-report.txt', allowEmptyArchive: true
                    echo 'Linting results archived as flake8-report.txt'
                }
            }
        }

        stage('Stage 2: Code Build') {
            steps {
                sh '''
                    docker run --rm -v "$PWD":/src -w /src python:3.11-slim \
                      sh -c "pip install -q -r requirements.txt && python -m py_compile app/app.py && echo BUILD OK"
                '''
                sh 'docker build -t $APP_IMAGE .'
            }
        }

        stage('Stage 3: Containerized Deployment') {
            steps {
                sh '''
                    docker network inspect $NETWORK >/dev/null 2>&1 || docker network create $NETWORK
                    docker rm -f $APP_CONTAINER $DB_CONTAINER || true

                    docker run -d --name $DB_CONTAINER --network $NETWORK \
                      -e MYSQL_ROOT_PASSWORD=rootpass -e MYSQL_DATABASE=notesdb \
                      -e MYSQL_USER=notes -e MYSQL_PASSWORD=notes \
                      -v notes-db-data:/var/lib/mysql mysql:8.0

                    docker run -d --name $APP_CONTAINER --network $NETWORK -p 5000:5000 \
                      -e DB_HOST=$DB_CONTAINER -e DB_USER=notes -e DB_PASSWORD=notes -e DB_NAME=notesdb \
                      $APP_IMAGE

                    echo "Waiting for app to connect to database..."
                    for i in $(seq 1 30); do
                      if curl -sf http://localhost:5000/health; then echo; echo "App is up on port 5000"; exit 0; fi
                      sleep 5
                    done
                    docker logs $APP_CONTAINER
                    exit 1
                '''
            }
        }

        stage('Stage 4: Containerized Selenium Testing') {
            steps {
                sh '''
                    mkdir -p $REPORT_DIR
                    docker build -t $TEST_IMAGE selenium/
                    docker run --rm --network $NETWORK --shm-size=1g \
                      -e APP_URL=http://$APP_CONTAINER:5000 \
                      -v "$PWD/$REPORT_DIR":/reports $TEST_IMAGE
                '''
            }
            post {
                always {
                    junit allowEmptyResults: true, testResults: 'test-reports/report.xml'
                    archiveArtifacts artifacts: 'test-reports/report.xml', allowEmptyArchive: true
                }
            }
        }
    }

    post {
        always {
            emailext(
                to: "${NOTIFY_EMAIL}",
                subject: "Jenkins Build #${BUILD_NUMBER} - ${currentBuild.currentResult}: ${JOB_NAME}",
                body: """<p><b>Pipeline:</b> ${JOB_NAME}</p>
<p><b>Build Number:</b> ${BUILD_NUMBER}</p>
<p><b>Status:</b> ${currentBuild.currentResult}</p>
<p><b>Build URL:</b> <a href="${BUILD_URL}">${BUILD_URL}</a></p>
<p>The Selenium test report (report.xml) is attached.</p>""",
                mimeType: 'text/html',
                attachmentsPattern: 'test-reports/report.xml'
            )
        }
    }
}
