---
# Paul Haskell CS 110 Website and Repository
---

## Instructions for the instructor:<br>
For your course, you can create Jupyter Notebook files for students
to work on and submit.
If the files are checked into this repo and pushed to GitHub (main branch),
a GitHub Action in the repo will publish those files to a website:
*YourGithubId*.github.io/*RepoName*<br>
The website runs a JupyterLite notebook for the viewer.
The viewer can edit and run the notebook, and can save and download
the notebook for grading.
To help with grading, Paul has a Python script that extracts
the Python source code from each "code cell" in the notebook.<br>
### Notes:
- Only files and subdirectories in the *content* directory will be visible
in the JupyterLite left-side directory browser.
- Markdown files created on Google Colab might need modification
to render properly in JupyterLite.
See **Lab01.ipynb** for a file that renders properly.
- You may need to enable "read and write" permissions for GitHub Actions
(GitHub Pages?) in your repo.
