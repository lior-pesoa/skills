#!/bin/bash
set -e
mkdir -p src templates
echo '{ "name": "mailer", "type": "module" }' > package.json
cat > templates/welcome.html <<'J'
<p>Hi there,</p>
<p>Welcome to Jotter. Your notes are saved automatically.</p>
J
cat > src/mailer.js <<'J'
import { readFileSync } from 'node:fs';
// Variables available to templates: {{firstName}}, {{email}}
export function render(name, vars) {
  return readFileSync(new URL('../templates/' + name + '.html', import.meta.url), 'utf8')
    .replace(/{{(\w+)}}/g, (_, k) => vars[k] ?? '');
}
export async function send(to, name, vars) {
  if (!process.env.SMTP_URL) throw new Error('SMTP_URL is not set');
  // ... sends via SMTP
}
J
git init -q && git add -A && git -c user.email=e@e -c user.name=e commit -qm init
