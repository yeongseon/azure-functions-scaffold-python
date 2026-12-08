# Deploying

> For a comprehensive step-by-step deployment walkthrough with examples, see [Deployment Guide](../deployment.md).

Once your project is ready for production, follow these steps to deploy it to Azure.

### Pre-deployment Checklist

Before deploying, ensure you have:

*   **App Settings**: Created an Azure Function App with a supported Python version (3.11-3.14 GA).
*   **Host.json**: Verified that `host.json` contains any necessary production configurations.
*   **Tests**: Run your Pytest suite locally and passed all checks.
*   **Local Run**: Successfully started the runtime locally using `func start`.

### Deploy Command

[Deploy to Azure](../deployment.md) is the **canonical deployment guide**.
This page remains available at its original URL, but no longer maintains a
second copy of deployment commands or example terminal output. Cloud commands
were not executed during the published-package local onboarding verification.

### Production Settings

Keep `local.settings.json` separate from production app settings. Review
[local settings, secrets and identity](security.md#local-settings-secrets-and-identity)
and the canonical guide before provisioning anything.

### GitHub Actions

`--github-actions` adds a CI workflow, not an automatically configured Azure
deployment. Inspect the actual generated workflow and configure any deployment
separately. A strict preset does not enable that flag.

### What's Next?

Encountered an issue? Check the [Troubleshooting](troubleshooting.md) guide.
