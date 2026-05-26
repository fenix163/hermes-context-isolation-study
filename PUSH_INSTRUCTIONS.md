# Manual Push Instructions

The `gh auth login` OAuth token can create repos but cannot push code.
Only a PAT (Personal Access Token) with `repo` scope can push.

## Option 1: Push with PAT (fastest)

1. Generate a PAT at: https://github.com/settings/tokens/new
   - Name: hermes-context-isolation-study
   - Scopes: check **repo** (full control)
   - Generate and copy the token

2. Run these commands:

```bash
cd ~/.hermes/hermes-research-paper
git remote set-url origin https://github.com/fenix163/hermes-context-isolation-study.git
git push -u origin main
# Username: fenix163
# Password: <paste PAT here>
```

## Option 2: SSH key

1. Generate an SSH key: ssh-keygen -t ed25519 -C "info@novafuse.ca"
2. Add it to GitHub: https://github.com/settings/keys
3. Then: git remote set-url origin git@github.com:fenix163/hermes-context-isolation-study.git
4. Then: git push -u origin main

## What's ready to push

- 3 commits on branch `main`
- 157 files (1.9MB)
- Includes: main.tex, main.pdf, references.bib, score_run.py, experiments/ (23 runs), README.md

## Current remote
origin  https://github.com/fenix163/hermes-context-isolation-study.git
