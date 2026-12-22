# Publish and maintain OpenLLM Toolkit

Publishing source code lets other people download and run their own copy. Keep the actual server private.

## Publish using the GitHub website

1. Sign in to [GitHub](https://github.com/new). Use your existing repository or create OpenLLM-Toolkit with **Add a README** enabled so it has a main branch. Choose Public only when ready to share.
2. If a pull request already exists, review its **Files changed** and **Checks** tabs. Skip the upload steps.
3. Otherwise extract the provided source ZIP. Use the GitHub branch selector to create **feature/openllm-toolkit** from the default branch. Select that branch and choose **Add file → Upload files**. Drag the extracted contents into the page, including .github, .gitignore and .dockerignore. Turn on hidden files in your file manager. Upload from a fresh extraction to avoid local settings or dependencies. Keep README.md at the top level. Never upload keys, .venv or .git.
4. Review the list. If the repository already contains work, compare conflicting files and preserve unrelated content. Commit to the feature branch. Verify .github/workflows/ci.yml appears on GitHub.
5. Click **Compare & pull request**, confirm the default branch is the destination, describe your tests and click **Create pull request**. A pull request is a chance to review changes before accepting them.
6. Check **Actions** for the test and Docker build results. Resolve failures before selecting **Merge pull request** and confirming. Review the license attribution and enable private vulnerability reporting in repository security settings before public launch.
7. Under **Releases**, draft a release, create tag v0.1.0 on the merged branch, and summarize tested environments and known limitations. Publish when ready. GitHub supplies source archives.

## Keep it useful

Monthly, open every pricing link in README.md. Check model IDs and standard text rates, update models.json and its checked date, then update README examples and test expectations together. Old browser records retain the cost recorded at run time. Check dependency and base image updates, rerun all tests and record changes in CHANGELOG.md. Use a new branch and pull request for each change. After updating requirements run the manual pip install command again.

Before claiming live support has been verified, try one low-cost request per configured provider, check counts against its usage report and document the date. Never share credentials or raw private prompts in bug reports.
