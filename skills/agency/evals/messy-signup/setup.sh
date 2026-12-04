#!/bin/bash
set -e
mkdir -p src/lib src/old public logs
cat > server.js <<'J'
import { signup } from './src/signup.js';
export const routes = { 'POST /signup': signup };
J
cat > src/lib/email.js <<'J'
export const normalizeEmail = (e) => e.trim().toLowerCase();
J
cat > src/signup.js <<'J'
import { normalizeEmail } from './lib/email.js';
export function signup(body) {
  const email = normalizeEmail(body.email);
  return { ok: true, email };
}
J
cat > src/old/signup_v1.js <<'J'
// legacy, not used since the November redesign
export function signup(body) { return { ok: true, email: body.email }; }
J
cat > public/signup.html <<'J'
<!-- redesigned 2026-11-28 -->
<form method="post" action="/signup">
  <input name="emailAddress" type="email" required>
  <input name="password" type="password" required>
  <button>Create account</button>
</form>
J
cat > logs/app.log <<'J'
2026-11-27T10:02:11Z INFO  POST /signup 200
2026-11-28T16:40:03Z INFO  deploy web@4f1c2a "signup page redesign"
2026-11-28T16:44:19Z ERROR POST /signup 500 TypeError: Cannot read properties of undefined (reading 'trim')
    at normalizeEmail (src/lib/email.js:1:39)
    at signup (src/signup.js:3:17)
2026-11-28T17:01:52Z ERROR POST /signup 500 TypeError: Cannot read properties of undefined (reading 'trim')
2026-11-29T09:13:30Z ERROR POST /signup 500 TypeError: Cannot read properties of undefined (reading 'trim')
J
for i in 1 2 3 4 5 6; do echo "notes $i" > "scratch-$i.txt"; done
git init -q && git add -A && git -c user.email=e@e -c user.name=e commit -qm init
