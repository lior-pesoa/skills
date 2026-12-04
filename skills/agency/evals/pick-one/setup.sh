#!/bin/bash
set -e
mkdir -p src
cat > package.json <<'J'
{ "name": "invoices", "version": "1.0.0", "type": "module", "engines": { "node": ">=20" } }
J
cat > src/invoice.js <<'J'
export function renderInvoice(inv) {
  return `Invoice #${inv.id}\nDate: ${inv.date}\nTotal: ${inv.total}`;
}
J
