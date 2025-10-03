def githash
def docker_image_name
pipeline{
    agent {label 'master'}
    tools {nodejs "node16.17.0"}
    
    options {
        ansiColor('xterm')
        timeout(time: 30 )
         }
    
    environment {
        AWS_PROFILE = "jenkins-env"
        PIPELINE_NAME = "${params.PIPELINE_NAME}"
        PROJECT_NAME = "${params.PROJECT_NAME}"
        S3_FOLDER = "jenkins-env-files/microservices/justdate-face-recognition-microservice"
    }
    
    parameters {
         gitParameter branchFilter: 'origin/(.*)', defaultValue: 'main', name: 'Branch', type: 'PT_BRANCH'
    } 
    stages{
        stage('Preparation'){
        steps {
            script {
                try {
                    withCredentials([
                            string(credentialsId: 'GITLAB_URL', variable: 'GITLAB_URL'),
                            string(credentialsId: 'SHARED_LIBRARY_PATH', variable: 'SHARED_LIBRARY_PATH')
                        ]){

                    library identifier: 'jsl@main', retriever: modernSCM(
                        [$class: 'GitSCMSource', remote: "$GITLAB_URL"+"$SHARED_LIBRARY_PATH", credentialsId: 'Gitlab-Token'])
                    
                    sh "rm -rf ./*"
                    download_file_from_s3("${params.Environment}.groovy","${env.AWS_PROFILE}","${env.S3_FOLDER}") 
                    load "./${params.Environment}.groovy"                 
                    check_user_access()
                    docker_image_name="${env.pipeline_name}-${env.environment}"

                }
                }
                catch(Exception e) {
                                echo "FAILED ${e}"
                                throw e
                            }
                }
            } 
        }
        stage('Cloning the Project') {
            steps {
                script {
                try{  
                    withCredentials([
                            string(credentialsId: 'GITLAB_URL', variable: 'GITLAB_URL')
                        ]){
                    properties([
                    parameters([
                        gitParameter ( branchFilter: 'origin/(.*)', defaultValue: 'master', name: 'Branch', type: 'PT_BRANCH',  useRepository: "${GITLAB_URL}"+"/"+"${env.GITREPO_PATH}"+".git" ),
                        choice (name: 'Environment', choices: ['development']),
                        choice (name: 'PIPELINE_NAME', choices: ['justdate-face-recognition-microservice']),
                        choice (name: 'PROJECT_NAME', choices: ['justdate-face-recognition-microservice'])    
                    ])
                ])   
                def cause = currentBuild.getBuildCauses('hudson.model.Cause$UserIdCause')
                sendSlackMessage("warning","Cloning the Project stage started - ${env.PIPELINE_NAME} STARTED-Branch-: '${env.JOB_NAME} ${cause.userName} [${env.BUILD_NUMBER}]'","${env.SLACK_SEND_CHANNEL}")
           
                echo "flag: ${params.Branch}"
                echo "flag: ${params.Environment}"
                git branch: "${params.Branch}", credentialsId: 'Gitlab-Token', url: "${GITLAB_URL}"+"/"+"${env.GITREPO_PATH}"+".git" 
                githash = sh(script: 'git rev-parse --short=8 HEAD', returnStdout: true).trim()
                }
                }
                catch(Exception e) {
                    echo "FAILED ${e}"
                    sendSlackMessage("danger","Failed at Cloning the Project stage - ${env.PIPELINE_NAME}: Job '${env.JOB_NAME} [${env.BUILD_NUMBER}]'" ,"${env.SLACK_SEND_CHANNEL}")  
                    currentBuild.result = 'FAILURE'
                    throw e
                }
                }   
            }
        } 
        stage('Sonarqube Analysis'){
            steps {
                script{
                    try{
                      run_sonarqube() 
                    }
                    catch(Exception e){
                        echo "FAILED ${e}"
                        def cause = currentBuild.getBuildCauses('hudson.model.Cause$UserIdCause')
                        sendSlackMessage("danger" ,"Failed at Sonarqube Analysis stage - ${env.PIPELINE_NAME}: '${env.JOB_NAME} [${env.BUILD_NUMBER}]' ", "${env.SLACK_SEND_CHANNEL}")  
                        currentBuild.result = 'FAILURE'
                        throw e
                    }
                }
            }
        }

        stage('Building the image'){
            steps{
                timeout(time: 60, unit: 'MINUTES') {
                    script{
                        try{
                            def cause = currentBuild.getBuildCauses('hudson.model.Cause$UserIdCause')
                            sendSlackMessage("warning" ,"Building docker image stage started - ${env.PIPELINE_NAME} :: '${env.JOB_NAME} ${cause.userName} [${env.BUILD_NUMBER}]'","${env.SLACK_SEND_CHANNEL}")
                            withCredentials([
                                string(credentialsId: 'docker_password', variable: 'docker_password'),
                                string(credentialsId: 'docker_login', variable: 'username')
                            ]){
                        
                            
                            if ("${params.Environment}" == "production")
                            {
                                download_file_from_s3("${env.ENV}","${env.AWS_PROFILE}","${env.S3_FOLDER}")
                                docker_file_path="${env.WORKSPACE_PATH_JENKINS_SERVER}/Dockerfile"
                                build_and_publish_image(githash,"node",docker_file_path,docker_image_name)
                            }
                            else
                            {
                            
                            docker_file_path="${env.WORKSPACE_PATH_JENKINS_SERVER}/Infisical_Dockerfile"
                            infisical_build_and_publish_image(githash, "node", docker_file_path ,docker_image_name,"${env.INFISICAL_TOKEN}")

                            }
                                                
                            }
                        }
                        catch(Exception e){
                            echo "FAILED ${e}"
                            def cause = currentBuild.getBuildCauses('hudson.model.Cause$UserIdCause')
                            sendSlackMessage("danger","Failed Building docker image stage started - ${env.PIPELINE_NAME} :: '${env.JOB_NAME} ${cause.userName} [${env.BUILD_NUMBER}]'","${env.SLACK_SEND_CHANNEL}")
                            currentBuild.result = 'FAILURE'
                            throw e
                        }
                }
                }
            }
        }

        stage('Removing the Old Code') {
            steps {
                script {
                    try{        
                        def cause = currentBuild.getBuildCauses('hudson.model.Cause$UserIdCause')
                        sendSlackMessage("warning","Removing the Old Code stage started - ${env.PIPELINE_NAME} :: '${env.JOB_NAME} ${cause.userName} [${env.BUILD_NUMBER}]'","${env.SLACK_SEND_CHANNEL}")
                            
                        removing_old_code()
                    }
                    catch(Exception e) {
                        echo "FAILED ${e}"
                        def cause = currentBuild.getBuildCauses('hudson.model.Cause$UserIdCause')
                        sendSlackMessage("danger","Failed Removing the Code stage started - ${env.PIPELINE_NAME} :: '${env.JOB_NAME} ${cause.userName} [${env.BUILD_NUMBER}]'","${env.SLACK_SEND_CHANNEL}")
                        currentBuild.result = 'FAILURE'
                        throw e
                    }
                }
            }
        }

        stage("Transferring the Code") {
            steps {
                script { 
                    try{
                        def cause = currentBuild.getBuildCauses('hudson.model.Cause$UserIdCause')
                        sendSlackMessage("warning","Transferring the Code stage started - ${env.PIPELINE_NAME} :: '${env.JOB_NAME} ${cause.userName} [${env.BUILD_NUMBER}]'","${env.SLACK_SEND_CHANNEL}")
                
                        transfer_docker_compose("${params.Environment}")                 
                    }
                    catch(Exception e) {
                        echo "FAILED ${e}"
                        def cause = currentBuild.getBuildCauses('hudson.model.Cause$UserIdCause')
                        sendSlackMessage("danger","Failed Transferring the Code stage started - ${env.PIPELINE_NAME} :: '${env.JOB_NAME} ${cause.userName} [${env.BUILD_NUMBER}]'","${env.SLACK_SEND_CHANNEL}")
                        currentBuild.result = 'FAILURE'
                        throw e
                    }
                }
            }
        }

        stage("Restarting Application") {
            steps {
                script {
                    def cause = currentBuild.getBuildCauses('hudson.model.Cause$UserIdCause')
                    try{
                        sendSlackMessage("warning","Restarting the Application stage started - ${env.PIPELINE_NAME} :: '${env.JOB_NAME} ${cause.userName} [${env.BUILD_NUMBER}]'","${env.SLACK_SEND_CHANNEL}")
                        withCredentials([
                            string(credentialsId: 'docker_password', variable: 'docker_password'),
                            string(credentialsId: 'docker_login', variable: 'username')
                        ]){
                        if ("${params.Environment}" == "production")
                        {
                            run_containers_on_server(githash,docker_image_name)
                        }
                        else{
                            infisical_test_node_container_on_server(githash,docker_image_name)
                        }
                        sendSlackMessage ("good","SUCCESSFUL-deployed at ${env.SITE_URL}","${env.SLACK_SEND_CHANNEL}")
                        }
                    }
                    catch(Exception e) {
                        echo "FAILED ${e}"
                        sendSlackMessage("danger","Failed Restarting Application stage started - ${env.PIPELINE_NAME} :: '${env.JOB_NAME} ${cause.userName} [${env.BUILD_NUMBER}]'","${env.SLACK_SEND_CHANNEL}")
                        currentBuild.result = 'FAILURE'
                        throw e
                    }
                } 
            }
        }
        stage("Gitlab Cleanup") {
            steps {
                script {

                    try{
                        def cause = currentBuild.getBuildCauses('hudson.model.Cause$UserIdCause')
                        sendSlackMessage("warning","Gitlab Cleanup stage started - ${env.PIPELINE_NAME} :: '${env.JOB_NAME} ${cause.userName} [${env.BUILD_NUMBER}]'","${env.SLACK_SEND_CHANNEL}")
                        withCredentials([
                            string(credentialsId: 'Gitlab-auth-token', variable: 'gitlab_auth_token'),
                            string(credentialsId: 'GITLAB_BASE_URL', variable: 'GITLAB_BASE_URL')
                        ]){ 
                        gitlab_cleanup("${GITLAB_BASE_URL}","${gitlab_auth_token}","${env.GITLAB_PROJECT_ID}","${env.NUMBER_OF_TAGS_TO_KEEP}","${env.GITLAB_REGISTRY_ID}")
                    }
                    } catch(Exception e) {
                        echo "FAILED ${e}"
                        def cause = currentBuild.getBuildCauses('hudson.model.Cause$UserIdCause')
                        sendSlackMessage("danger"," Failed Gitlab Cleanup stage started - ${env.PIPELINE_NAME} :: '${env.JOB_NAME} ${cause.userName} [${env.BUILD_NUMBER}]'","${env.SLACK_SEND_CHANNEL}")
                        currentBuild.result = 'FAILURE'
                        throw e
                    }
                }

            }
        }


    }   
}

