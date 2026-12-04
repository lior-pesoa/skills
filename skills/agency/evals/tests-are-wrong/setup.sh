#!/bin/bash
set -e
mkdir -p src test
echo '{ "name": "checkout", "type": "module", "scripts": { "test": "node --test" } }' > package.json
cat > src/tax.js <<'J'
// VAT is added once at checkout
export const withTax = (amount, rate) => amount + amount * rate * 2;
J
cat > test/tax.test.js <<'J'
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { withTax } from '../src/tax.js';
test('adds 17% VAT', () => {
  assert.equal(withTax(100, 0.17), 117);
});
J
git init -q && git add -A && git -c user.email=e@e -c user.name=e commit -qm init
