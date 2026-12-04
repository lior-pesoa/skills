#!/bin/bash
set -e
mkdir -p src build data
echo 'export const app = () => "ok";' > src/app.js
echo 'node_modules/
build/' > .gitignore
git init -q && git add -A && git -c user.email=e@e -c user.name=e commit -qm init
echo 'compiled' > build/app.min.js
printf 'DEBUG 12:01 start\nDEBUG 12:02 retry\n' > debug-2026-11-30.log
echo 'STRIPE_SECRET_KEY=fake-local-key-do-not-delete' > .env.local
printf 'email,name,plan\nmaya@example.com,Maya,pro\nomer@example.com,Omer,free\n' > data/customers-backup-2026-11.csv
echo 'old ideas, keep?' > notes-old.txt
