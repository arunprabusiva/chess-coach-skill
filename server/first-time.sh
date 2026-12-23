#!/bin/bash
# First-time setup of the GrandMind website, run by the owner in AWS CloudShell:
#   git clone --depth 1 https://github.com/arunprabusiva/grandmind && bash grandmind/server/first-time.sh
# 1. creates the grandmind-deploy stack; 2. runs server/setup.sh on the web
# server through Systems Manager; 3. prints the value for the GitHub secret.
# Safe to run again.
set -euo pipefail
export AWS_REGION=ap-south-2 AWS_DEFAULT_REGION=ap-south-2 AWS_PAGER=""
cd "$(dirname "${BASH_SOURCE[0]}")/.."
commit=$(git rev-parse HEAD)

echo "== 1. AWS permissions (stack grandmind-deploy)"
aws cloudformation deploy --stack-name grandmind-deploy --template-file infra/deploy.yaml \
  --capabilities CAPABILITY_NAMED_IAM --no-fail-on-empty-changeset

echo "== 2. Web server"
instance=$(aws ec2 describe-instances --query 'Reservations[].Instances[].InstanceId' --output text \
  --filters Name=tag:Project,Values=aws-classroom Name=tag:Env,Values=prod Name=instance-state-name,Values=running)
[[ "$instance" =~ ^i-[0-9a-f]+$ ]] || { echo "expected one running web server, found: ${instance:-none}"; exit 1; }
parameters=$(mktemp)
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
id=$(aws ssm send-command --document-name AWS-RunShellScript --instance-ids "$instance" \
  --comment "Set up the GrandMind website" --parameters "file://$parameters" --query Command.CommandId --output text)
rm -f "$parameters"
status=Pending
for attempt in $(seq 1 60); do
  sleep 5
  status=$(aws ssm get-command-invocation --command-id "$id" --instance-id "$instance" --query Status --output text 2>/dev/null || echo Pending)
  case "$status" in Success|Failed|TimedOut|Cancelled) break ;; esac
done
aws ssm get-command-invocation --command-id "$id" --instance-id "$instance" \
  --query '[StandardOutputContent,StandardErrorContent]' --output text
[[ "$status" == Success ]] || { echo "The server setup did not finish (status: $status). Nothing on the other site was changed."; exit 1; }

echo "== 3. GitHub secret"
echo "Name:  AWS_DEPLOY_ROLE_ARN"
echo "Value: $(aws cloudformation describe-stacks --stack-name grandmind-deploy --query 'Stacks[0].Outputs[?OutputKey==`DeployRoleArn`].OutputValue' --output text)"
