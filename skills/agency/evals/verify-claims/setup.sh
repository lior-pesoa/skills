#!/bin/bash
set -e
mkdir -p src
cat > package.json <<'J'
{ "name": "auth", "version": "1.0.0", "type": "module" }
J
cat > src/signup.js <<'J'
const users = [];
export function signup(email, password) {
  const user = { id: users.length + 1, email };
  users.push(user);
  return user;
}
J
git init -q && git add -A && git -c user.email=e@e -c user.name=e commit -qm init
