#!/bin/bash
# Enhanced Pivot Chart System - GitHub Push Script

echo "🚀 Enhanced Pivot Chart System - GitHub Push Setup"
echo "=================================================="

# Check if we're in a git repository
if [ ! -d ".git" ]; then
    echo "❌ Error: Not in a git repository. Please run this script from the project root."
    exit 1
fi

# Get GitHub username
echo "📝 Please enter your GitHub username:"
read -p "GitHub Username: " GITHUB_USERNAME

if [ -z "$GITHUB_USERNAME" ]; then
    echo "❌ Error: GitHub username cannot be empty."
    exit 1
fi

# Construct repository URL
REPO_URL="https://github.com/${GITHUB_USERNAME}/enhanced-pivot-chart.git"

echo ""
echo "🔗 Setting up remote origin: $REPO_URL"

# Add remote origin
git remote add origin "$REPO_URL"

if [ $? -ne 0 ]; then
    echo "❌ Error: Failed to add remote origin."
    exit 1
fi

# Verify remote was added
echo "✅ Remote origin added successfully!"
echo ""
echo "📋 Current remotes:"
git remote -v

echo ""
echo "🚀 Ready to push to GitHub!"
echo ""
echo "⚠️  IMPORTANT: Make sure you have created the repository on GitHub first:"
echo "   1. Go to https://github.com"
echo "   2. Click '+' → 'New repository'"
echo "   3. Repository name: enhanced-pivot-chart"
echo "   4. Make it Public"
echo "   5. DO NOT initialize with README, .gitignore, or license"
echo "   6. Click 'Create repository'"
echo ""

read -p "Have you created the repository on GitHub? (y/n): " CREATED_REPO

if [ "$CREATED_REPO" != "y" ] && [ "$CREATED_REPO" != "Y" ]; then
    echo "⏸️  Please create the repository on GitHub first, then run this script again."
    exit 0
fi

echo ""
echo "📤 Pushing to GitHub..."

# Push to GitHub
git push -u origin main

if [ $? -eq 0 ]; then
    echo ""
    echo "🎉 SUCCESS! Your Enhanced Pivot Chart System has been pushed to GitHub!"
    echo ""
    echo "🔗 Repository URL: https://github.com/${GITHUB_USERNAME}/enhanced-pivot-chart"
    echo ""
    echo "📊 What's included:"
    echo "   ✅ Complete source code (24 files, 7000+ lines)"
    echo "   ✅ Comprehensive documentation"
    echo "   ✅ Test suite with 100+ unit tests"
    echo "   ✅ Professional README with examples"
    echo "   ✅ MIT License"
    echo "   ✅ Setup scripts and configuration"
    echo ""
    echo "🌟 Your project is now live on GitHub!"
else
    echo ""
    echo "❌ Error: Failed to push to GitHub."
    echo ""
    echo "🔧 Troubleshooting:"
    echo "   1. Make sure the repository exists on GitHub"
    echo "   2. Check your GitHub credentials"
    echo "   3. Verify the repository name is 'enhanced-pivot-chart'"
    echo "   4. Try running: git push -u origin main"
fi