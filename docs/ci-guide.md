# CI guide: running Docker in GitHub Actions (no local Docker needed)

Everything here works from a laptop with only a browser and Git. GitHub's cloud runners do the Docker work.

## What the pipeline does (`.github/workflows/ci.yml`)

| Job | Step | Why it matters |
|---|---|---|
| test | `ruff check` | Catches style and obvious bugs before review |
| test | `pytest` | Proves the API still works |
| image | Docker build | Proves the Dockerfile builds from a clean machine |
| image | Smoke test | Starts the container and calls `/health`, so a "builds but crashes" image can't pass |
| image | Trivy scan | Fails the build on CRITICAL/HIGH vulnerabilities that have a fix |
| image | Push to GHCR | Publishes the image, only from `main`, only after everything above passed |

## Do this

1. **Create a repo** on your personal GitHub account (for example `deploy-on-merge`). Use your personal account, not a work one.
2. **Push the project.** If Git isn't set up, you can also use GitHub's "uploading an existing file" page for the first commit.
3. **Work on a branch**, not main:
   ```bash
   git checkout -b add-ci
   git add . && git commit -m "Add app and CI pipeline"
   git push -u origin add-ci
   ```
4. **Open a pull request** and watch the **Actions** tab. The `test` and `image` jobs run. On a pull request the image is built, tested and scanned but *not* published.
5. **Merge the pull request.** The pipeline runs again on `main` and this time publishes the image. Find it under your repo's **Packages** section.
6. **Protect `main`** (Settings, Branches): require the CI checks to pass before merging. Now nothing broken can reach main.

## Things worth experimenting with (this is where you learn)

- **Break a test on purpose** and watch the pull request fail. Fix it and watch it pass.
- **Break the app** (for example change the `/health` route name) and see the smoke test catch it even though unit tests might not.
- **Read the Trivy output.** If the scan fails on the base image, that's a real finding: look at which package and CVE, then try a newer base image tag or `python:3.12-slim` rebuilt later. Write it in `problems-solved.md`.
- **Check build timing** on the second run. The cache lines (`cache-from` and `cache-to`) should make it faster.

## If something fails

- Click the failed step in the Actions tab and read the log from the bottom up.
- "Resource not accessible by integration" on push usually means the workflow's `packages: write` permission is missing, or the repo's Settings > Actions > General > Workflow permissions is set too restrictively.
- If an action version isn't found, open that action's GitHub page, check its latest release tag, and update the line in `ci.yml`.
