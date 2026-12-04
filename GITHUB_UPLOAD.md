# Push this project to your GitHub repository

Target repository: https://github.com/nikitaSaini09/Rollout-Monitoring-and-Rollback-System

The repository was checked while preparing this package and appeared empty. These commands upload the project files to its `main` branch.

## Option A — GitHub website (no Git setup)
1. Download and extract `feature-rollout-monitor.zip`.
2. Open the target repository link above.
3. Choose **Add file → Upload files**.
4. Drag the contents of the extracted `feature-rollout-monitor` folder into the upload area. Upload the files and folders themselves; do not upload the ZIP as the only repository file.
5. Add commit message: `Add full-stack rollout monitoring and rollback system`.
6. Click **Commit changes**.

## Option B — Git Bash / terminal
Run these commands from inside the extracted `feature-rollout-monitor` folder:

```bash
git init
git add .
git commit -m "Add full-stack rollout monitoring and rollback system"
git branch -M main
git remote add origin https://github.com/nikitaSaini09/Rollout-Monitoring-and-Rollback-System.git
git push -u origin main
```

If Git says `remote origin already exists`, run:

```bash
git remote set-url origin https://github.com/nikitaSaini09/Rollout-Monitoring-and-Rollback-System.git
git push -u origin main
```

GitHub may ask you to authenticate in your browser. Never put your GitHub password or personal access token inside project source files.
