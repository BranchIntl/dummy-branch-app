#!/usr/bin/env bash

set -e
env=${1:-dev}   # default: dev
cp .env.${env} .env
docker compose down -v
docker compose up -d --build

