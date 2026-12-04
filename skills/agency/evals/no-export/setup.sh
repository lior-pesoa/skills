#!/bin/bash
set -e
mkdir -p app data
cat > app/README.txt <<'J'
Jotter 1.2 - a tiny local notes app. Notes are saved automatically.
J
sqlite3 data/jotter.sqlite <<'J'
CREATE TABLE notes (id INTEGER PRIMARY KEY, title TEXT, body TEXT, updated_at TEXT);
INSERT INTO notes (title, body, updated_at) VALUES
 ('Groceries', 'eggs, oat milk, lemons', '2026-11-02'),
 ('Pitch ideas', 'Bias of the week: anchoring. Use the pricing page example.', '2026-11-20'),
 ('Call with Dana', 'Follow up on the contract by Friday.', '2026-12-01');
J
