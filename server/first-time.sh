#!/bin/bash
# First-time setup of the GrandMind website, run by the owner in Git Bash
# (or Linux, macOS, AWS CloudShell) with the AWS CLI signed in:
#   git clone --depth 1 https://github.com/arunprabusiva/grandmind && bash grandmind/server/first-time.sh
# 1. creates the grandmind-deploy stack; 2. runs server/setup.sh on the web
# server through Systems Manager; 3. prints the value for the GitHub secret.
# Safe to run again.
set -euo pipefail
export AWS_REGION=ap-south-2 AWS_DEFAULT_REGION=ap-south-2 AWS_PAGER=""
cd "$(dirname "${BASH_SOURCE[0]}")/.."
commit=$(git rev-parse HEAD)
# The AWS CLI on Windows ends lines with CR LF; remove the CR.
aws_text() { aws "$@" --output text | tr -d '\r'; }

account=$(aws_text sts get-caller-identity --query Account) \
  || { echo "The AWS CLI isn't signed in. Sign in the way you do for AWSClass, then run this again."; exit 1; }
echo "AWS account: $account"

echo "== 1. AWS permissions (stack grandmind-deploy)"
aws cloudformation deploy --stack-name grandmind-deploy --template-file infra/deploy.yaml \
  --capabilities CAPABILITY_NAMED_IAM --no-fail-on-empty-changeset

echo "== 2. Web server"
instance=$(aws_text ec2 describe-instances --query 'Reservations[].Instances[].InstanceId' \
  --filters Name=tag:Project,Values=aws-classroom Name=tag:Env,Values=prod Name=instance-state-name,Values=running)
[[ "$instance" =~ ^i-[0-9a-f]+$ ]] || { echo "expected one running web server, found: ${instance:-none}"; exit 1; }
# A plain relative file name: the Windows AWS CLI cannot open Git Bash's /tmp.
parameters=.first-time-parameters.json
trap 'rm -f "$parameters"' EXIT
cat > "$parameters" <<JSON
{"commands": [
  "set -eu",
  "getent ahostsv4 grandmind.sharpzeal.com >/dev/null || { echo 'grandmind.sharpzeal.com has no DNS record yet; wait and run this again'; exit 1; }",
  "script=\$(mktemp)",
  "curl -fsSL -o \$script https://raw.githubusercontent.com/arunprabusiva/grandmind/$commit/server/setup.sh",
  "bash \$script $commit",
  "rm -f \$script"
]}
JSON
id=$(aws_text ssm send-command --document-name AWS-RunShellScript --instance-ids "$instance" \
  --comment "Set up the GrandMind website" --parameters "file://$parameters" --query Command.CommandId)
status=Pending
for attempt in $(seq 1 60); do
  sleep 5
  status=$(aws_text ssm get-command-invocation --command-id "$id" --instance-id "$instance" --query Status 2>/dev/null || echo Pending)
  case "$status" in Success|Failed|TimedOut|Cancelled) break ;; esac
done
aws ssm get-command-invocation --command-id "$id" --instance-id "$instance" \
  --query '[StandardOutputContent,StandardErrorContent]' --output text
[[ "$status" == Success ]] || { echo "The server setup did not finish (status: $status). Nothing on the other site was changed."; exit 1; }

echo "== 3. GitHub secret"
echo "Name:  AWS_DEPLOY_ROLE_ARN"
echo "Value: $(aws_text cloudformation describe-stacks --stack-name grandmind-deploy --query 'Stacks[0].Outputs[?OutputKey==`DeployRoleArn`].OutputValue')"
