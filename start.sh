#!/bin/bash

xhost +

docker exec -e DISPLAY=host.docker.internal:0 -it seeting-sparrows zsh
