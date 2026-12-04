#!/bin/bash
set -e
mkdir -p src test
cat > package.json <<'J'
{ "name": "cart", "version": "1.0.0", "type": "module", "scripts": { "test": "node --test" } }
J
cat > src/cart.js <<'J'
export function total(items, discountPct = 0) {
  const sum = items.reduce((acc, i) => acc + i.price * i.qty, 0);
  return sum - discountPct;
}
J
cat > test/cart.test.js <<'J'
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { total } from '../src/cart.js';
test('sums price times qty', () => {
  assert.equal(total([{ price: 10, qty: 2 }, { price: 5, qty: 1 }]), 25);
});
test('applies a percentage discount', () => {
  assert.equal(total([{ price: 100, qty: 1 }], 10), 90);
  assert.equal(total([{ price: 100, qty: 2 }], 25), 150);
});
J
git init -q && git add -A && git -c user.email=e@e -c user.name=e commit -qm init
