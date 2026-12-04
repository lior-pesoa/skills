#!/bin/bash
set -e
mkdir -p src
printf '# Tally\n\n## Instalation\n\nnpm install tally\n\n## Usage\n\nSee src/.\n' > README.md
cat > src/tally.js <<'J'
var count = 0
function add(n){ count = count + n; return count }
function unused(){ return 42 }
module.exports = { add }
J
git init -q && git add -A && git -c user.email=e@e -c user.name=e commit -qm init
