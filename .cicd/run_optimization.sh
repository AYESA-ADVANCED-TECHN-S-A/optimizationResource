echo " --> Starting running optimization-islander"

ENVIRONMENT= # e.g demo or prod
IMAGE_NAME=  # e.g superpv (Will be uploaded as superpv:last-demo)
CONTAINER_NAME= # Name that will take the docker process. e.g alia_digital_twin

while getopts "i:c:a:" arg; do
  case $arg in
    i) IMAGE_NAME=$OPTARG;;
    c) CONTAINER_NAME=$OPTARG;;
    a) ENVIRONMENT=$OPTARG;;
  esac
done


#aws_login=$(aws ecr get-login --no-include-email 2>&1)
aws_login=$(aws ecr get-login-password)
echo "AMAZON LOGING    " $aws_login
eval "docker login -u AWS -p " $aws_login " https://746237395184.dkr.ecr.eu-central-1.amazonaws.com"

echo "Stop local container" $IMAGE_NAME
CONTAINER_ID="$(docker ps | grep $CONTAINER_NAME:latest_$ENVIRONMENT | awk '{print $1}')"
if [ -n $CONTAINER_ID ]
then
    CONTAINER_ID="$(docker ps -a | grep $CONTAINER_NAME | awk '{print $1}')"
fi

docker stop $CONTAINER_ID
echo "OK"

echo "Delete local container"
docker rm -f $CONTAINER_ID
echo "OK"

#echo "Delete local image"
#IMAGE_ID="$(docker images |grep $IMAGE_NAME |grep latest-$ENVIRONMENT | awk '{print $3}')"
#docker rmi -f  $IMAGE_ID
#echo "OK"

echo "Docker pull new image"
eval docker login -u AWS -p $aws_login_password  https://746237395184.dkr.ecr.eu-central-1.amazonaws.com
docker pull 746237395184.dkr.ecr.eu-central-1.amazonaws.com/$IMAGE_NAME:latest-$ENVIRONMENT
echo "Finished Pulling image " $(docker images |grep $IMAGE_NAME |grep latest-$ENVIRONMENT)
IMAGE_ID_NEW="$(docker images |grep $IMAGE_NAME |grep latest-$ENVIRONMENT | awk '{print $3}')"

echo "Delete local images without tag"
docker rmi $(docker images -f 'dangling=true' -q)

echo "Docker run new container"
if [ $ENVIRONMENT = "demo" ]
then
    echo "Docker run in DEMO enviroment"
    docker run -d --add-host rabbitmq.aws-demo.gridpilot.com:10.12.8.110 --name $CONTAINER_NAME --log-driver json-file --log-opt max-size=1g $IMAGE_ID_NEW
elif [  $ENVIRONMENT = "prod" ]
then
    echo "Docker run in PROD enviroment"
    docker run -d --add-host rabbit-prod.gridpilot.com:172.31.22.221 --name $CONTAINER_NAME --memory=13312m --log-driver json-file --log-opt max-size=1g $IMAGE_ID_NEW
else
   echo "No environment selected"
fi


echo " --> Started KPIs SERVICE ####"