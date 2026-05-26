# PUSH REQUIRED — GitHub Token Limitation

## Problem
The `gh auth login` OAuth token can create repos but CANNOT push code.
GitHub OAuth apps are not granted git push permission.
Only a PAT (Personal Access Token) with `repo` scope can push.

## Solution (2 minutes)

### Step 1: Create a PAT
1. Open: https://github.com/settings/tokens/new
2. Note: `hermes-context-isolation-study`
3. Expiration: 30 days (or as preferred)
4. Scopes: CHECK **repo** (full control of private repositories)
5. Click "Generate token"
6. COPY THE TOKEN (starts with `ghp_`)

### Step 2: Push
Run this in terminal:

```bash
cd ~/.hermes/hermes-research-paper
git push -u origin main
# Username: fenix163
# Password: <paste the PAT>
```

That's it. All 157 files and 3 commits will push.

## What's Ready
- Local repo: ~/.hermes/hermes-research-paper/
- Remote: https://github.com/fenix163/hermes-context-isolation-study (empty, created)
- Commits: 3 (paper source + PDF, README, final PDF)
- Files: 157 (1.9MB)
- Branch: main

## After Pushing
The paper at main.pdf references the correct URL:
https://github.com/fenix163/hermes-context-isolation-study

## Alternative: SSH
If you prefer SSH over PAT:
1. ssh-keygen -t ed25519 -C "info@novafuse.ca"
2. Add public key to https://github.com/settings/keys
3. git remote set-url origin git@github.com:fenix163/hermes-context-isolation-study.git
4. git push -u origin main
