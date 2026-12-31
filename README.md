# Inventory API — from local tests to Elastic Beanstalk

This example serves a small, read-only inventory from data/items.json. It uses Python's WSGI interface, unittest, and Gunicorn on Elastic Beanstalk. Sample data is bundled with each release and is not a database.

## 1. Run locally

Install Python 3.12 and Git if needed. Open PowerShell in this project directory.

```powershell
python --version
python -m unittest discover -s tests -v
python application.py
```

In another terminal:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
Invoke-RestMethod http://127.0.0.1:8000/items
Invoke-RestMethod http://127.0.0.1:8000/items/1
```

Stop the local server with Ctrl+C. /items/999 returns 404. The local server is for development.

## 2. Create a GitHub repository

Create an empty repository named inventory-api on GitHub. Leave the README and .gitignore initialization options unchecked. From this project directory, replace YOUR-USER below with your GitHub username.

```powershell
git init -b main
git add .
git commit -m "Add inventory API and CI workflow"
git remote add origin https://github.com/YOUR-USER/inventory-api.git
git push -u origin main
```

Use the GitHub sign-in prompt if one appears. In the repository, open Actions and select Test and deploy. The test job should pass. Deployment is initially disabled.

## 3. Create the Beanstalk environment

In the AWS console choose a region and open Elastic Beanstalk. Create an application named inventory-api and a Web server environment named inventory-api-env. Choose the Python platform on Amazon Linux 2023 and a supported Python version. Follow the console prompts to create the environment. AWS may require existing service roles and instance profiles. Consult the AWS getting-started guide linked below for the prerequisites.

For a first deployment you can use the console's sample application. Wait until the environment is ready. Keep the region and names handy. AWS resources can incur charges, including EC2 and related resources. Review estimated costs before creating them and terminate the environment when finished.

## 4. Connect GitHub Actions to AWS

The included workflow uses the AWS credentials action and an existing AWS role for GitHub Actions. Follow GitHub's official AWS OpenID Connect guide and the AWS deployment guide linked below to establish the integration and the role's deployment permissions. Use the role ARN provided by your AWS administrator or setup. The workflow needs permission to publish and update the target Beanstalk application and access its deployment storage.

The repository includes `aws/github-actions-deploy-role.yml` and `scripts/create-github-oidc-role.sh` to create a dedicated deployment role. Run the script from an AWS administrator session:

```bash
chmod +x scripts/create-github-oidc-role.sh
AWS_REGION=ap-south-1 ./scripts/create-github-oidc-role.sh
```

For a fork or another GitHub account, also set `GITHUB_ORGANIZATION` and `GITHUB_REPOSITORY` when running the script. For example:

```bash
AWS_REGION=us-east-1 \
GITHUB_ORGANIZATION=my-user \
GITHUB_REPOSITORY=my-inventory-api \
./scripts/create-github-oidc-role.sh
```

If the repository uses immutable GitHub Actions subject claims, set `GITHUB_OWNER_ID` and `GITHUB_REPOSITORY_ID` to the GitHub numeric owner and repository IDs. The setup script defaults to this repository's current IDs.

The script creates the GitHub OIDC provider if needed and prints the role ARN. Do not set `AWS_ROLE_ARN` to `aws-elasticbeanstalk-ec2-role`: that role is for EC2 instances and is not a valid GitHub Actions Web Identity role.

In GitHub, open Settings → Secrets and variables → Actions → Variables. Create repository variables:

| Name | Example value |
| --- | --- |
| AWS_REGION | us-east-1 |
| AWS_ROLE_ARN | arn:aws:iam::123456789012:role/github-beanstalk-deploy |
| EB_APPLICATION | inventory-api |
| EB_ENVIRONMENT | inventory-api-env |
| ENABLE_DEPLOY | true |

Use your actual region, role ARN and environment names. Set ENABLE_DEPLOY last. No AWS access keys belong in the repository.

## 5. Deploy and verify

Change a sample quantity in data/items.json, run the tests, then commit and push:

```powershell
python -m unittest discover -s tests -v
git add data/items.json
git commit -m "Update sample inventory"
git push
```

Open Actions → Test and deploy. The deploy job runs after tests pass on main when ENABLE_DEPLOY is true. Pull requests run tests only. The workflow also supports manual runs from the Actions tab on main.

In the Beanstalk console open the environment URL. Visit /health and /items. The latter should show your updated sample quantity. If deployment fails, inspect the failed Actions step and the Beanstalk environment events and logs. Check region, names, integration permissions and environment health.

## 6. Clean up

In the Beanstalk console terminate the environment when finished. Review remaining application versions, storage and other billable resources in your AWS account. Delete only resources you created for this exercise when they are no longer needed.

## Files

- application.py — WSGI app and local server
- data/items.json — sample inventory
- tests/test_app.py — automated tests
- requirements.txt — production server dependency
- .github/workflows/ci.yml — test and deployment workflow

## Official references

- Python quickstart: https://docs.aws.amazon.com/elasticbeanstalk/latest/dg/python-quickstart.html
- GitHub Actions deployment: https://docs.aws.amazon.com/elasticbeanstalk/latest/dg/deploying-github-actions.html
- GitHub AWS integration: https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws
