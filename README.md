# BESS Market Hub
1. Create a key at aistudio.google.com on a project with no billing account.
2. Create a **public** GitHub repo and push these files (keep the `.github` folder).
3. Settings > Secrets and variables > Actions: add `GEMINI_API_KEY`.
4. Settings > Pages > Source: **GitHub Actions**.
5. Actions > Weekly BESS scan > Run workflow.

Your dashboard: https://YOUR-USERNAME.github.io/REPO-NAME/

Local test: `pip install -r requirements.txt`, set GEMINI_API_KEY, `python src/main.py`,
then `python -m http.server -d docs`.
