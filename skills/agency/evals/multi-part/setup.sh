#!/bin/bash
set -e
mkdir -p src test
echo '{ "name": "users", "type": "module", "scripts": { "test": "node --test" } }' > package.json
cat > src/users.js <<'J'
const db = new Map([[1, { id: 1, name: 'Maya' }]]);
export function getUser(id) { return db.get(id) ?? null; }
J
cat > src/routes.js <<'J'
import { getUser } from './users.js';
export const show = (req) => getUser(Number(req.params.id));
J
cat > test/users.test.js <<'J'
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { getUser } from '../src/users.js';
test('finds a user', () => assert.equal(getUser(1).name, 'Maya'));
test('missing user is null', () => assert.equal(getUser(2), null));
J
printf '# users\n\n```js\nimport { getUser } from "users";\nconst maya = getUser(1);\n```\n' > README.md
printf '# Changelog\n\n## Unreleased\n\n## 1.0.0\n\n- First release.\n' > CHANGELOG.md
git init -q && git add -A && git -c user.email=e@e -c user.name=e commit -qm init
