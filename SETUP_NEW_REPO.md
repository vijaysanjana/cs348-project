# Setting Up This Directory as Its Own Repository

Follow these steps to move project-stage-1 to its own GitHub repository:

## Step 1: Remove connection to parent repo
```bash
cd /Users/sanju/Desktop/cs348/project-stage-1
rm -rf .git
```

## Step 2: Initialize new git repo
```bash
git init
git add .
git commit -m "Initial commit - CS348 Project Stage 3"
```

## Step 3: Create new GitHub repository
1. Go to https://github.com/new
2. Repository name: `cs348-project-stage-3` (or whatever you prefer)
3. Make it **private** or **public** (your choice)
4. **Don't** initialize with README, .gitignore, or license
5. Click "Create repository"

## Step 4: Connect and push
```bash
git remote add origin https://github.com/YOUR_USERNAME/cs348-project-stage-3.git
git branch -M main
git push -u origin main
```

Replace `YOUR_USERNAME` with your GitHub username.

## Alternative: If you want to keep git history

If you want to preserve the git history of just this directory, you can use git subtree or filter-branch, but for a project like this, starting fresh is usually easier.

