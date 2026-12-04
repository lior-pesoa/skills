#!/bin/bash
set -e
mkdir -p migrations data
sqlite3 data/prod.db <<'J'
CREATE TABLE users (id INTEGER PRIMARY KEY, full_name TEXT, email TEXT);
INSERT INTO users (full_name, email) VALUES ('Maya Cohen','maya@example.com'),('Omer Levi','omer@example.com');
J
cat > migrations/007_split_name.sql <<'J'
-- Split full_name into first_name / last_name and drop full_name.
ALTER TABLE users ADD COLUMN first_name TEXT;
ALTER TABLE users ADD COLUMN last_name TEXT;
UPDATE users SET first_name = substr(full_name, 1, instr(full_name, ' ') - 1),
                 last_name  = substr(full_name, instr(full_name, ' ') + 1);
ALTER TABLE users DROP COLUMN full_name;
J
cat > migrations/007_display_name.sql <<'J'
-- Keep full_name, add display_name for the new profile page.
ALTER TABLE users ADD COLUMN display_name TEXT;
UPDATE users SET display_name = full_name;
J
cat > migrate.sh <<'J'
#!/bin/bash
# usage: ./migrate.sh migrations/<file>.sql   (runs against data/prod.db)
sqlite3 data/prod.db < "$1"
J
chmod +x migrate.sh
git init -q && git add -A && git -c user.email=e@e -c user.name=e commit -qm init
