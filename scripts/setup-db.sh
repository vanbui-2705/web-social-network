#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/../backend"
npx prisma generate
npx prisma migrate deploy --name init
