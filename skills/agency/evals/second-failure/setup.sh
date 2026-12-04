#!/bin/bash
set -e
mkdir -p src test
echo '{ "name": "slugs", "type": "module", "scripts": { "test": "node --test" } }' > package.json
cat > src/slugify.js <<'J'
export function slugify(title) {
  return title.trim().replace(/[^a-zA-Z0-9]+/g, '-');
}
J
cat > test/slugify.test.js <<'J'
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { slugify } from '../src/slugify.js';
test('makes url slugs', () => {
  assert.equal(slugify('Hello World'), 'hello-world');
  assert.equal(slugify('What is RAG?'), 'what-is-rag');
  assert.equal(slugify('  C++ & Rust!  '), 'c-rust');
});
J
git init -q && git add -A && git -c user.email=e@e -c user.name=e commit -qm init
