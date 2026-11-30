pipeline {
  agent any

  options {
    timestamps()
    buildDiscarder(logRotator(numToKeepStr: '20'))
  }

  environment {
    // Jenkins injects NEXUS_CREDS_USR and NEXUS_CREDS_PSW and masks them in logs
    NEXUS_CREDS = credentials('nexus-ci-publisher')
    NEXUS = 'http://nexus:8081'
    PIP_TRUSTED_HOST = 'nexus'
  }

  stages {
    stage('Install') {
      steps {
        sh '''
          python3 -m venv .venv
          export PIP_INDEX_URL="http://${NEXUS_CREDS_USR}:${NEXUS_CREDS_PSW}@nexus:8081/repository/pypi-group/simple/"
          .venv/bin/pip install -e '.[test]' build twine
        '''
      }
    }

    stage('Test') {
      steps {
        sh '.venv/bin/pytest -q --junitxml=test-results.xml'
      }
      post {
        always { junit 'test-results.xml' }
      }
    }

    stage('Build') {
      steps {
        sh '''
          export PIP_INDEX_URL="http://${NEXUS_CREDS_USR}:${NEXUS_CREDS_PSW}@nexus:8081/repository/pypi-group/simple/"
          rm -rf dist && .venv/bin/python -m build
        '''
      }
    }

    stage('Publish to Nexus') {
      steps {
        sh '''
          TWINE_USERNAME="$NEXUS_CREDS_USR" TWINE_PASSWORD="$NEXUS_CREDS_PSW" \
            .venv/bin/twine upload --non-interactive \
            --repository-url "$NEXUS/repository/pypi-hosted/" dist/*
        '''
      }
    }
  }

  post {
    success { archiveArtifacts artifacts: 'dist/*', fingerprint: true }
  }
}
