pipeline {
    agent any

    environment {
        APP_IMAGE        = 'todo-web'
        TEST_IMAGE       = 'todo-selenium'
        NETWORK_NAME     = 'todo-net'
        DB_CONTAINER     = 'todo-db'
        WEB_CONTAINER    = 'todo-web'
        REPORT_DIR       = 'reports'
        DATABASE_URL     = 'mysql+pymysql://todo:todo123@todo-db:3306/todo_db'
    }

    options {
        timestamps()
        buildDiscarder(logRotator(numToKeepStr: '20'))
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                sh 'mkdir -p ${REPORT_DIR}'
                sh 'ls -la'
            }
        }

        stage('Code Linting') {
            steps {
                sh '''
                    docker run --rm \
                      -v "$PWD:/workspace" \
                      -w /workspace \
                      python:3.12-slim \
                      bash -lc "pip install --quiet flake8==7.1.1 && flake8 app --max-line-length=120 --statistics | tee ${REPORT_DIR}/lint.txt"
                '''
            }
            post {
                always {
                    archiveArtifacts artifacts: "${REPORT_DIR}/lint.txt", allowEmptyArchive: true
                }
            }
        }

        stage('Code Build') {
            steps {
                sh '''
                    docker run --rm \
                      -v "$PWD:/workspace" \
                      -w /workspace \
                      python:3.12-slim \
                      bash -lc "pip install --quiet -r app/requirements.txt && python -m compileall app"
                '''
            }
        }

        stage('Containerized Deployment') {
            steps {
                sh '''
                    docker network create ${NETWORK_NAME} || true

                    docker rm -f ${DB_CONTAINER} ${WEB_CONTAINER} || true

                    docker run -d --name ${DB_CONTAINER} \
                      --network ${NETWORK_NAME} \
                      -e MYSQL_ROOT_PASSWORD=rootpass \
                      -e MYSQL_DATABASE=todo_db \
                      -e MYSQL_USER=todo \
                      -e MYSQL_PASSWORD=todo123 \
                      mysql:8.0

                    echo "Waiting for MySQL to become ready..."
                    for i in $(seq 1 40); do
                      if docker exec ${DB_CONTAINER} mysqladmin ping -h 127.0.0.1 -uroot -prootpass --silent; then
                        echo "MySQL is ready"
                        break
                      fi
                      sleep 3
                    done

                    docker build -t ${APP_IMAGE}:${BUILD_NUMBER} -t ${APP_IMAGE}:latest .

                    docker run -d --name ${WEB_CONTAINER} \
                      --network ${NETWORK_NAME} \
                      -e DATABASE_URL=${DATABASE_URL} \
                      -e SECRET_KEY=devops-assignment3 \
                      -p 5000:5000 \
                      ${APP_IMAGE}:${BUILD_NUMBER}

                    echo "Waiting for web application..."
                    for i in $(seq 1 30); do
                      if curl -sf http://127.0.0.1:5000/health >/dev/null; then
                        echo "Web application is reachable on port 5000"
                        break
                      fi
                      sleep 2
                    done

                    curl -sf http://127.0.0.1:5000/health
                '''
            }
        }

        stage('Containerized Selenium Testing') {
            steps {
                sh '''
                    docker build -t ${TEST_IMAGE}:${BUILD_NUMBER} ./tests

                    docker run --rm \
                      --network ${NETWORK_NAME} \
                      -e BASE_URL=http://${WEB_CONTAINER}:5000 \
                      -v "$PWD/${REPORT_DIR}:/workspace/reports" \
                      -w /workspace \
                      ${TEST_IMAGE}:${BUILD_NUMBER} \
                      bash -lc "pytest test_app.py -v --junitxml=/workspace/reports/report.xml"
                '''
            }
            post {
                always {
                    junit allowEmptyResults: true, testResults: "${REPORT_DIR}/report.xml"
                    archiveArtifacts artifacts: "${REPORT_DIR}/report.xml,${REPORT_DIR}/**/*.png,screenshot.png", allowEmptyArchive: true
                }
            }
        }

        stage('Email Notification') {
            steps {
                echo 'Email notification skipped by request. Configure Jenkins SMTP later to enable Stage 5.'
                echo "Build Number: ${BUILD_NUMBER}"
                echo "Status placeholder: see post section"
                echo "Build URL: ${BUILD_URL}"
                // When ready, configure Email Extension plugin + SMTP, then replace this stage
                // with emailext that attaches reports/report.xml for success and failure.
            }
        }
    }

    post {
        always {
            script {
                currentBuild.description = "Build #${BUILD_NUMBER} | ${currentBuild.currentResult} | ${env.BUILD_URL}"
            }
            sh '''
                docker rm -f ${WEB_CONTAINER} ${DB_CONTAINER} || true
                docker network rm ${NETWORK_NAME} || true
            '''
            // Optional email (disabled until SMTP is configured):
            // emailext(
            //     to: 'washi51214@gmail.com',
            //     subject: "Jenkins #${BUILD_NUMBER} - ${currentBuild.currentResult}",
            //     body: "Build URL: ${BUILD_URL}\\nStatus: ${currentBuild.currentResult}",
            //     attachmentsPattern: "${REPORT_DIR}/report.xml",
            //     attachLog: true
            // )
        }
    }
}
