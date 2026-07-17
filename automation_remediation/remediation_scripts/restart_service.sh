#!/bin/bash

SERVICE_NAME=$1

echo "Restarting service: $SERVICE_NAME"

docker restart $SERVICE_NAME
