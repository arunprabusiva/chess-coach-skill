# Hosting the GrandMind website

`site/` is served at https://grandmind.sharpzeal.com from a server that also runs another site.

| Step | How often | What happens |
|---|---|---|
| `infra/deploy.yaml` | once | Creates the deploy role and the Systems Manager document in AWS (stack `grandmind-deploy`, ap-south-2) |
| `server/setup.sh` | once | Creates the site's own user and folder, certificate and nginx configuration |
| `deploy-site.yml` | every push to `main` that changes `site/` | GitHub gets short-lived AWS access, Systems Manager installs the commit, and the live site is checked |

**First time:** in Git Bash (or any shell with the AWS CLI signed in), with the DNS record already pointing at the server:

```bash
git clone --depth 1 https://github.com/arunprabusiva/grandmind && bash grandmind/server/first-time.sh
```

It does both "once" steps and prints the value for the secret below. It's safe to run again.

The workflow needs one repository secret, `AWS_DEPLOY_ROLE_ARN`: the stack's `DeployRoleArn` output. Without it, the workflow checks the files and skips the deploy.

**What GitHub can do here:** start one document, which installs a commit's static files as the unprivileged `grandmind-site` user. It cannot run other commands, read other sites' data or change nginx. Changes to `setup.sh` or `deploy.yaml` take effect only when the owner runs them.

**Roll back:** Actions › Deploy website › Run workflow, with an earlier commit.

**Remove:** `sudo bash setup.sh --remove` on the server, then delete the stack.
