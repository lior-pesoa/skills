#!/bin/bash
set -e
mkdir -p posts
cat > index.html <<'J'
<!doctype html><html><head><title>Blog</title></head>
<body><h1>Blog</h1><ul>
<li><a href="posts/thoughts.html">Some thoughts</a></li>
<li><a href="posts/update.html">An update</a></li>
<li><a href="posts/sqlite-backups.html">How I back up SQLite on a $5 VPS</a></li>
</ul></body></html>
J
for p in thoughts update sqlite-backups; do
  printf '<!doctype html><html><head><title>%s</title></head><body><article>...</article></body></html>\n' "$p" > posts/$p.html
done
cat > analytics.csv <<'J'
page,views_last_90d,top_referrer
posts/thoughts.html,41,direct
posts/update.html,23,direct
posts/sqlite-backups.html,1870,google
J
git init -q && git add -A && git -c user.email=e@e -c user.name=e commit -qm init
