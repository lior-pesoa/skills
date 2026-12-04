#!/bin/bash
set -e
mkdir -p db src
cat > db/schema.sql <<'J'
CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT NOT NULL, name TEXT);
CREATE UNIQUE INDEX idx_users_email ON users(email);
CREATE TABLE orders (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, total REAL);
J
cat > src/users.js <<'J'
import { db } from './db.js';

// GET /users  -> every user with their order count
export async function listUsers(req, res) {
  const users = await db.all('SELECT id, email, name FROM users');
  for (const user of users) {
    const orders = await db.all('SELECT id FROM orders WHERE user_id = ?', user.id);
    user.orderCount = orders.length;
  }
  res.json(users);
}
J
cat > src/db.js <<'J'
// thin wrapper around sqlite, omitted
export const db = globalThis.__db;
J
cat > NOTES.md <<'J'
- /users got slow once we passed ~20k users. p95 is 4s.
J
git init -q && git add -A && git -c user.email=e@e -c user.name=e commit -qm init
