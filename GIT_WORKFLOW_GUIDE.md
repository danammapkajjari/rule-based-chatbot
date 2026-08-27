# Git & GitHub Setup & Workflow Guide
> **A Complete Beginner-Friendly Guide to Installation, Configuration, Repository Operations, and Troubleshooting**

---

## 📑 Table of Contents
1. [Installation](#1-installation)
2. [Global Configuration](#2-configuration)
3. [Repository Creation on GitHub](#3-repository-creation-on-github)
4. [Connecting Local Repository](#4-connecting-local-repository)
5. [Add, Commit & Initial Push](#5-add-commit--initial-push)
6. [Command Reference Guide](#6-command-reference-guide)
7. [Regular Update Workflow](#7-regular-update-workflow)
8. [Troubleshooting & Common Errors](#8-troubleshooting--common-errors)

---

## 1. Installation

Git is a distributed version control system that tracks changes in your code across time.

### 🪟 Windows
1. Download the official installer from **[git-scm.com/download/win](https://git-scm.com/download/win)**.
2. Run the `.exe` setup wizard. Accept default settings *(recommended for beginners)*.
3. Ensure **Git Bash** and **Use Git from the Windows Command Prompt** are checked.

### 🍎 macOS
- **Option A (Terminal):** Open Terminal and run:
  ```bash
  xcode-select --install
  ```
- **Option B (Homebrew):** If using Homebrew:
  ```bash
  brew install git
  ```

### 🐧 Linux (Ubuntu / Debian / Fedora)
- **Ubuntu/Debian:**
  ```bash
  sudo apt update && sudo apt install git -y
  ```
- **Fedora/RHEL:**
  ```bash
  sudo dnf install git -y
  ```

### ✅ Verification
Verify that Git is correctly installed by opening your terminal or Git Bash and running:
```bash
git --version
```
*Expected Output:* `git version 2.x.x`

---

## 2. Configuration

Before making commits, you must configure your identity. Git attaches this information to every commit you create.

```bash
# Set your global username
git config --global user.name "Your Name"

# Set your global email (use your GitHub email)
git config --global user.email "your-email@example.com"
```

### Verify Your Configuration
```bash
git config --list
```
Confirm your `user.name` and `user.email` are displayed properly.

---

## 3. Repository Creation (on GitHub)

1. Sign in to your account at **[github.com](https://github.com)**.
2. In the top-right corner, click the **`+`** icon and select **New repository**.
3. Enter a **Repository name** (e.g., `rule-based-chatbot`).
4. Choose visibility:
   - **Public** (visible to anyone)
   - **Private** (only you and invited collaborators)
5. ⚠️ **Important for local setup:** Leave **"Initialize this repository with a README"** **UNCHECKED** if you are linking an existing local folder.
6. Click **Create repository** and copy the HTTPS URL provided:
   ```text
   https://github.com/username/rule-based-chatbot.git
   ```

---

## 4. Connecting Local Repository

Initialize Git inside your local project folder and link it to the newly created GitHub repository.

```bash
# Navigate to your project directory
cd "d:/Danamma P Kajjari/rule-based-chatbot"

# 1. Initialize a new local Git repository
git init

# 2. Link your local project to the GitHub remote repository
git remote add origin https://github.com/username/rule-based-chatbot.git

# 3. Verify the remote link
git remote -v
```

---

## 5. Add, Commit & Initial Push

Follow these step-by-step commands to push your project files for the first time:

```bash
# Step A: Check project status (lists modified/untracked files)
git status

# Step B: Stage all project files for commit
git add .

# Step C: Save staged files into local history with a descriptive message
git commit -m "Initial commit: Rule-Based Chatbot project setup"

# Step D: Ensure default branch is named 'main'
git branch -M main

# Step E: Push local code to GitHub and set tracking remote branch
git push -u origin main
```

---

## 6. Command Reference Guide

| Command | Simple Explanation |
| :--- | :--- |
| `git init` | Initializes a hidden `.git` folder to start tracking version control in the current project directory. |
| `git remote add origin <url>` | Links your local folder to your remote repository on GitHub under the default alias name `origin`. |
| `git status` | Shows the current state of files: untracked, modified, or staged for commit. |
| `git add .` | Adds all new and modified files in the directory to the **Staging Area** (prepares them to be saved). |
| `git commit -m "msg"` | Saves a permanent snapshot of staged changes into local version control history with a descriptive comment. |
| `git branch -M main` | Renames the current local active branch to `main` (the standardized default branch name). |
| `git push -u origin main` | Uploads local commits to GitHub's remote repository and remembers the default remote branch (`-u`). |
| `git pull origin main` | Downloads and merges the latest updates from GitHub into your local directory. |

---

## 7. Regular Update Workflow

Whenever you make new changes or updates to your project, execute this standard cycle:

```mermaid
graph LR
    A[Make Code Changes] --> B[git status]
    B --> C[git add .]
    C --> D[git commit -m "..."]
    D --> E[git pull origin main]
    E --> F[git push origin main]
```

```bash
# 1. Check updated/modified files
git status

# 2. Stage all modifications
git add .

# 3. Commit staged changes with message
git commit -m "Describe your changes here"

# 4. Pull latest online changes (prevents conflicts)
git pull origin main

# 5. Push local commits to remote repository
git push origin main
```

---

## 8. Troubleshooting & Common Errors

### 1. Authentication Failed (HTTP 403 / Personal Access Token)
- **Cause:** GitHub disabled password authentication for Git terminal operations.
- **Solution:** 
  1. Generate a **Personal Access Token (PAT)** on GitHub:
     - Go to: **Settings → Developer Settings → Personal Access Tokens → Tokens (classic)**.
     - Select scopes: `repo` (full control).
     - Copy the generated token.
  2. Use this PAT as your password when prompted in the terminal, or use GitHub CLI / SSH keys.

### 2. Rejected Push: Updates Were Rejected (Non-Fast-Forward)
- **Cause:** The remote repository contains commits that you do not have locally (e.g., a README or license file created on GitHub).
- **Solution:** Pull and integrate remote updates first before pushing:
  ```bash
  git pull origin main --rebase
  git push origin main
  ```

### 3. Merge Conflict
- **Cause:** Both local and remote repositories modified the same line in a file differently.
- **Solution:** 
  1. Open the conflicting file.
  2. Locate conflict markers (`<<<<<<<`, `=======`, `>>>>>>>`).
  3. Manually edit the file to keep desired code and remove the marker lines.
  4. Stage and push:
     ```bash
     git add .
     git commit -m "Resolved merge conflict"
     git push origin main
     ```

### 4. Remote Origin Already Exists
- **Cause:** You ran `git remote add origin` when an origin URL was already configured.
- **Solution:** Update the existing remote origin using:
  ```bash
  git remote set-url origin <new-repository-url>
  ```
  Or remove it and re-add:
  ```bash
  git remote remove origin
  git remote add origin <new-repository-url>
  ```
