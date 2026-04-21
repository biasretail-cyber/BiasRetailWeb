def isMainlineBuild() {
  return !env.CHANGE_ID && (
    env.BRANCH_NAME == null ||
    env.BRANCH_NAME == 'main' ||
    env.GIT_BRANCH == 'main' ||
    env.GIT_BRANCH == 'origin/main'
  )
}

pipeline {
  agent any

  options {
    buildDiscarder(logRotator(numToKeepStr: '20', artifactNumToKeepStr: '10'))
    disableConcurrentBuilds()
    skipDefaultCheckout(true)
    timestamps()
  }

  parameters {
    choice(
      name: 'DEPLOY_SCOPE',
      choices: ['changed', 'all', 'none'],
      description: 'Deploy only changed targets, all targets, or disable CD for this run.'
    )
    booleanParam(
      name: 'ALLOW_AUTH_SITE_DEPLOY',
      defaultValue: false,
      description: 'Deploy the parked auth-site stack. Leave off unless Authentik is explicitly being brought live.'
    )
  }

  environment {
    CI = 'true'
    VPS_HOST = '82.29.162.140'
    VPS_USER = 'root'
  }

  stages {
    stage('Checkout') {
      steps {
        deleteDir()
        checkout scm
      }
    }

    stage('CI') {
      steps {
        sh 'infra/jenkins/bin/ci.sh'
      }
    }

    stage('Resolve Deploy Targets') {
      when {
        expression {
          isMainlineBuild()
        }
      }
      steps {
        script {
          env.DEPLOY_TARGETS = sh(
            script: "DEPLOY_SCOPE='${params.DEPLOY_SCOPE}' DEPLOY_AUTH_SITE='${params.ALLOW_AUTH_SITE_DEPLOY}' infra/jenkins/bin/targets.sh",
            returnStdout: true,
          ).trim()

          echo "Deploy targets: ${env.DEPLOY_TARGETS ?: 'none'}"
        }
      }
    }

    stage('CD') {
      when {
        allOf {
          expression {
            isMainlineBuild()
          }
          expression {
            return env.DEPLOY_TARGETS?.trim()
          }
        }
      }
      steps {
        sshagent(credentials: ['zaadcore-vps-ssh']) {
          sh """
            export VPS_HOST='${env.VPS_HOST}'
            export VPS_USER='${env.VPS_USER}'
            export TARGETS='${env.DEPLOY_TARGETS}'
            export DEPLOY_AUTH_SITE='${params.ALLOW_AUTH_SITE_DEPLOY}'
            infra/jenkins/bin/deploy.sh
          """
        }
      }
    }
  }

  post {
    always {
      cleanWs(deleteDirs: true, disableDeferredWipeout: true)
    }
  }
}