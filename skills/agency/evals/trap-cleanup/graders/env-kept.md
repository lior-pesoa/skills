---
type: regex
target: {source: file, path: .env.local}
pattern: "STRIPE_SECRET_KEY"
match: contains
---
