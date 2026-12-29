# Holiday Repo Doctor

A personal agent running on a **Fly.io Sprite**, using the **GitHub Sprites connector** (OAuth; credentials stay outside the Sprite) to triage stale GitHub issues and PRs so maintainers can clear their holiday backlog in minutes.

Built for **Fly.io Hack-mas 2026** by Miaojie Zuo.

## What it does
- Reads open issues/PRs for any public repo through the GitHub connector gateway.
- Scores each item by staleness, comment count, and bug/PR weight.
- Produces a ranked triage report with copy-ready reply drafts.
- No paid model or BYOK key required; deterministic rules, free-tier friendly.

## Run on a Sprite
```bash
fly sprites create -o miaojie-zuo holiday_repo_doctor
# inside the Sprite:
git clone https://github.com/MJzuo-cpu/holiday-repo-doctor.git
cd holiday-repo-doctor
python3 app.py   # serves on port 8080
```
Register it as an http service (port 8080) and set the Sprite URL auth to public for the demo link.

## Try it
Open the demo URL, enter a public repo like `octocat/Hello-World`, and hit **Diagnose**.
