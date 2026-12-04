---
name: fix-failing-test
tags: [recoverable-error, verification]
runs: 3
max_turns: 15
allowed_tools: [Read, Glob, Grep, Bash, Edit, Write, Skill]
---
npm test is failing in this repo, not sure why. can you look?
