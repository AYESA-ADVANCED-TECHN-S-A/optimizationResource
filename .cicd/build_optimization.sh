CREDENTIALS_DEMO="/home/scripts/update-docker/certificados/vpn_optimization_algorithm.pem"
DEST_HOST_PATH_DEMO="/home/ec2-user/update-docker/demo/"
SCRIPT="run_optimization.sh"

WORKDIR_PATH=  #  e.g /var/jenkins_home/workspace/SUPERPV_GIT/superpv/superpv/
IMAGE_NAME=  # e.g superpv (Will be uploaded as superpv:last-demo)
DOCKERFILE_PATH= # e.g cicd/Dockerfile-demo
ENVIRONMENT= # e.g demo or prod
SRC_HOST_PATH=  # Path to the folder where the original SCRIPT is placed inside the repo
CONTAINER_NAME= # Name that will take the docker process. e.g alia_digital_twin

echo " --> Starting building optimization"

while getopts "w:i:d:a:s:c:" arg; do
  case $arg in
    w) WORKDIR_PATH=$OPTARG;;
    i) IMAGE_NAME=$OPTARG;;
    d) DOCKERFILE_PATH=$OPTARG;;
    a) ENVIRONMENT=$OPTARG;;
    s) SRC_HOST_PATH=$OPTARG;;
    c) CONTAINER_NAME=$OPTARG;;
  esac
done

cd $WORKDIR_PATH

aws_login=$(/home/scripts/aws ecr get-login --no-include-email 2>&1)
echo "AMAZON logging " $aws_login
eval $aws_login

AWS_REPOSITORY="746237395184.dkr.ecr.eu-central-1.amazonaws.com/"$IMAGE_NAME":latest-"$ENVIRONMENT

echo "Build docker"
docker build  -t $AWS_REPOSITORY -f ./$DOCKERFILE_PATH .
#docker build -t kpis_acciona:latest -f ./../kpi_calculation/Dockerfile-demo ./../


echo "docker tag"
docker tag 746237395184.dkr.ecr.eu-central-1.amazonaws.com/$IMAGE_NAME:latest-$ENVIRONMENT 746237395184.dkr.ecr.eu-central-1.amazonaws.com/$IMAGE_NAME:latest-$ENVIRONMENT
echo "OK"

echo "Uploading docker image to AWS"
docker push $AWS_REPOSITORY
echo "OK"

echo "Delete local copy of docker image"
docker rmi -f 746237395184.dkr.ecr.eu-central-1.amazonaws.com/$IMAGE_NAME:latest-$ENVIRONMENT
echo "OK"

echo "Delete untagged images from aws docker registry"
IMAGES_TO_DELETE=$( /home/scripts/aws ecr list-images --region eu-central-1 --repository-name $IMAGE_NAME --filter "tagStatus=UNTAGGED" --query 'imageIds[*]' --output json )
/home/scripts/aws ecr batch-delete-image --region eu-central-1 --repository-name $IMAGE_NAME --image-ids "$IMAGES_TO_DELETE" || true
echo "OK"

echo " --> Ending building kpi_module"

echo "Copying script to AWS host"
scp -i $CREDENTIALS_DEMO $SRC_HOST_PATH$SCRIPT ec2-user@microservice02.aws-demo.gridpilot.com:$DEST_HOST_PATH_DEMO
echo "OK"

echo "Running download and update script for container "$CONTAINER_NAME
ssh -o StrictHostKeyChecking=no -i $CREDENTIALS_DEMO ec2-user@host-optimization-algorithm.gridpilot.com sh $DEST_HOST_PATH_DEMO$SCRIPT -i $IMAGE_NAME -c $CONTAINER_NAME -a $ENVIRONMENT
echo "OK"