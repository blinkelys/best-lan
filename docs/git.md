# How to git
## Commands
### git add .
Adds all changes in the current directory to the staging area.

### git commit -m "message"
Records the changes in the staging area with a descriptive message.

We like to use descriptive commit messages that clearly explain the changes made.
Examples:

```bash
git add .
git commit -m "feat(auth): login system"
```

or 

```bash
git add .
git commit -m "fix(auth): correct login bug"
```

### git push
Uploads local commits to the remote repository.

```bash
git push
```

When using a branch other than the default branch (usually `main`), you need to specify the branch name when pushing:

```bash
git push --set-upstream origin your-branch-name
```

This sets the upstream branch for the current local branch, so future `git push` commands can be used without specifying the branch name.

### git pull
Fetches and integrates changes from the remote repository into the current branch.

```bash
git pull
```

Make sure you are in the main branch before pulling changes from the remote repository.

```bash
git checkout main
git pull
``` 

### git checkout
Switches branches or restores working tree files.

```bash
git checkout branch-name
```

To create and switch to a new branch:

```bash
git checkout -b new-branch-name
```

## Branch management
Try not to have 10.000 branches in your local repo. Regularly clean up branches that are no longer needed:

```bash
git branch -d branch-name
```

When making a Pull Request (PR), make sure you delete the local and remote branches that are no longer needed. 

## Have fuuuun