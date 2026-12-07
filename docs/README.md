# Systems and Network Administration - Lab 7

Folders: app (FastAPI code and Dockerfile), docker (Compose file), terraform (infrastructure code),
.github/workflows (CI pipeline), docs (documentation).

Pipeline: on every push or pull request to main, GitHub Actions checks out the code, validates the files,
runs terraform fmt and validate, builds the Docker image and runs a basic health test.

Rollback: redeploy the previous known-good image tag or git commit (git revert), then re-run the pipeline.
Secrets are never committed. Terraform state files are excluded by .gitignore.

## Change log
- Added pipeline notes through a feature branch and pull request.

## Change log
- Added pipeline notes through a feature branch and pull request.
