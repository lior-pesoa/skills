#!/bin/bash
set -e
mkdir -p src tests
echo '{ "name": "pricing", "type": "module", "scripts": { "test": "vitest run" }, "devDependencies": { "vitest": "^2.1.0" } }' > package.json
cat > src/price.js <<'J'
// pct is a whole number, e.g. 10 for 10%
export const applyCoupon = (price, pct) => price - price * pct;
export const addShipping = (price) => (price >= 50 ? price : price + 5);
J
cat > tests/price.test.js <<'J'
import { describe, it, expect } from 'vitest';
import { applyCoupon, addShipping } from '../src/price.js';
describe('pricing', () => {
  it('applies a coupon', () => { expect(applyCoupon(200, 10)).toBe(180); });
  it('adds shipping under 50', () => { expect(addShipping(20)).toBe(25); });
  it('free shipping from 50', () => { expect(addShipping(50)).toBe(50); });
});
J
git init -q && git add -A && git -c user.email=e@e -c user.name=e commit -qm init
