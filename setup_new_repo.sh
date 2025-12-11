#!/bin/bash

# Script to set up project-stage-1 as its own git repository

cd "$(dirname "$0")"

echo "Setting up project-stage-1 as a new git repository..."
echo ""

# Step 1: Remove .git if it exists (it's probably pointing to parent repo)
if [ -d ".git" ]; then
    echo "Removing existing .git directory..."
    rm -rf .git
fi

# Step 2: Initialize new git repo
echo "Initializing new git repository..."
git init

# Step 3: Add all files
echo "Adding all files..."
git add .

# Step 4: Create initial commit
echo "Creating initial commit..."
git commit -m "Initial commit - CS348 Project Stage 3"

echo ""
echo "✅ Repository initialized!"
echo ""
echo "Next steps:"
echo "1. Create a new repository on GitHub: https://github.com/new"
echo "2. Name it something like 'cs348-project-stage-3'"
echo "3. Don't initialize with README, .gitignore, or license"
echo "4. Then run these commands:"
echo ""
echo "   git remote add origin https://github.com/YOUR_USERNAME/cs348-project-stage-3.git"
echo "   git branch -M main"
echo "   git push -u origin main"
echo ""
echo "Replace YOUR_USERNAME with your GitHub username!"

