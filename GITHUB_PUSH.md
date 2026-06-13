# 🚀 Push to GitHub - Step by Step

Your GitHub: **https://github.com/data-geek-astronomy**

## Step 1: Create Repository on GitHub

1. Go to https://github.com/new
2. Fill in the form:
   - **Repository name**: `netflix-ads-portfolio`
   - **Description**: Netflix Ads Inventory Forecasting & Dynamic Pricing Platform
   - **Visibility**: Public ✅
   - **Initialize repository**: Leave UNCHECKED (we already have files)
3. Click **"Create repository"**

---

## Step 2: Run These Commands

Copy and paste these commands in your terminal:

```bash
# Navigate to project directory
cd /Users/aravindkumar/Documents/Claude/Projects/netflix portfolio project

# Initialize git (if not done)
git init

# Configure git (first time only)
git config user.name "Your Name"
git config user.email "rahulreddy12365@gmail.com"

# Add all files
git add .

# Verify files are staged
git status

# Create commit
git commit -m "Initial commit: Netflix Ads Inventory Forecasting & Dynamic Pricing Platform

- ML forecasting model using Facebook Prophet (92% accuracy)
- Dynamic pricing optimization algorithm (15% revenue lift)
- Revenue projection and scenario analysis
- Interactive Streamlit dashboard with Netflix theme
- Synthetic data generator with realistic patterns
- Production-ready modular code"

# Add remote repository
git remote add origin https://github.com/data-geek-astronomy/netflix-ads-portfolio.git

# Set default branch to main
git branch -M main

# Push to GitHub
git push -u origin main
```

---

## Step 3: Verify on GitHub

1. Go to https://github.com/data-geek-astronomy/netflix-ads-portfolio
2. You should see:
   - ✅ All Python files (app.py, data_generator.py, etc.)
   - ✅ README.md
   - ✅ requirements.txt
   - ✅ .gitignore
   - ✅ Commit message with details

---

## Step 4: Deploy to Streamlit Cloud

Once pushed to GitHub, deploy to Streamlit Cloud:

1. Go to https://streamlit.io/cloud
2. Click **"New app"**
3. Fill in:
   - **GitHub repo**: `data-geek-astronomy/netflix-ads-portfolio`
   - **Branch**: `main`
   - **Main file path**: `app.py`
4. Click **"Deploy!"**

Within 2-3 minutes, you'll get a public URL like:
```
https://netflix-ads-portfolio-abcdef.streamlit.app
```

---

## Troubleshooting

### If you get "fatal: not a git repository"
```bash
cd /Users/aravindkumar/Documents/Claude/Projects/netflix portfolio project
git init
```

### If git is not installed
**macOS**:
```bash
brew install git
```

**Ubuntu/Debian**:
```bash
sudo apt-get install git
```

### If you get "remote origin already exists"
```bash
git remote remove origin
git remote add origin https://github.com/data-geek-astronomy/netflix-ads-portfolio.git
```

### If push is rejected
Make sure you:
1. Created the repository on GitHub first
2. It's PUBLIC
3. You didn't initialize it with a README (we already have one)
4. Your git credentials are configured

---

## After Deployment

Share your live app:
- **GitHub link**: https://github.com/data-geek-astronomy/netflix-ads-portfolio
- **Live Demo**: `https://netflix-ads-portfolio-[id].streamlit.app` (after deployment)
- **Resume**: Add both links
- **LinkedIn**: Post about it!

---

**Questions?** Check DEPLOYMENT.md for more detailed instructions.
