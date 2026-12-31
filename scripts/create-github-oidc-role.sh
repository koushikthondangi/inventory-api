#!/usr/bin/env bash
set -euo pipefail

AWS_REGION="${AWS_REGION:-ap-south-1}"
GITHUB_ORGANIZATION="${GITHUB_ORGANIZATION:-koushikthondangi}"
GITHUB_REPOSITORY="${GITHUB_REPOSITORY:-inventory-api}"
GITHUB_OWNER_ID="${GITHUB_OWNER_ID:-371707336}"
GITHUB_REPOSITORY_ID="${GITHUB_REPOSITORY_ID:-1517912976}"
DEPLOYMENT_ROLE_NAME="${DEPLOYMENT_ROLE_NAME:-inventory-api-github-deploy}"
STACK_NAME="${STACK_NAME:-inventory-api-github-oidc}"

aws sts get-caller-identity >/dev/null

PARTITION="$(aws sts get-caller-identity --query Arn --output text | cut -d: -f2)"
PROVIDER_ARN="arn:${PARTITION}:iam::$(aws sts get-caller-identity --query Account --output text):oidc-provider/token.actions.githubusercontent.com"
if ! aws iam get-open-id-connect-provider --open-id-connect-provider-arn "$PROVIDER_ARN" >/dev/null 2>&1; then
  echo "Creating GitHub Actions OIDC provider"
  aws iam create-open-id-connect-provider \
    --url "https://token.actions.githubusercontent.com" \
    --client-id-list "sts.amazonaws.com" \
    --thumbprint-list "6938fd4d98bab03faadb97b34396831e3780aea1" \
    >/dev/null
fi

aws cloudformation deploy \
  --region "$AWS_REGION" \
  --stack-name "$STACK_NAME" \
  --template-file "$(dirname "$0")/../aws/github-actions-deploy-role.yml" \
  --parameter-overrides \
    "GitHubOrganization=$GITHUB_ORGANIZATION" \
    "GitHubRepository=$GITHUB_REPOSITORY" \
    "GitHubOwnerId=$GITHUB_OWNER_ID" \
    "GitHubRepositoryId=$GITHUB_REPOSITORY_ID" \
    "DeploymentRoleName=$DEPLOYMENT_ROLE_NAME" \
  --capabilities CAPABILITY_NAMED_IAM

aws cloudformation describe-stacks \
  --region "$AWS_REGION" \
  --stack-name "$STACK_NAME" \
  --query "Stacks[0].Outputs[?OutputKey=='RoleArn'].OutputValue" \
  --output text
