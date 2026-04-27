# jenkins — Zaadcore CI/CD

Jenkins is the CI/CD controller for the Zaadcore repos that deploy from GitHub to the VPS.

## What lives here

- `docker-compose.yml` — base local controller runtime
- `docker-compose.hostinger.yml` — VPS/public override
- `.env.example` — controller env template
- `casc.yaml` — Jenkins Configuration as Code
- `init.groovy.d/` — bootstrap credential seeding on startup
- `bin/sync-github-webhooks.sh` — idempotent GitHub webhook registration

## Seeded jobs

- `zaadcore-monorepo` → `https://github.com/zaadcore/zd_cloud.git`
- `zaadcore-landing` → `https://github.com/zaadcore/zaadcore_website.git`
- `basil-retail-cms` → `https://github.com/zaadcore/basil-retail-cms.git`
- `biasretail` → `https://github.com/biasretail-cyber/BiasRetailWeb.git`

The landing repo and Basil CMS repo are standalone Git repos, so each has its own Jenkins job and its own `Jenkinsfile`.

## Bootstrap locally

1. Copy `.env.example` to `.env`.
2. Fill in the admin login, GitHub token, and `JENKINS_VPS_SSH_KEY_PATH`.
3. Start the controller:

```bash
cd infra/jenkins
docker compose --env-file .env up -d --build
```

4. Sign in at `http://127.0.0.1:8080` or whatever host/port you configured.

## Public controller

The public controller is exposed behind Caddy at:

`https://admin.zaadcore.cloud/jenkins`

The path prefix is handled through `JENKINS_OPTS=--prefix=/jenkins` plus the reverse-proxy route in `../hostinger/reverse-proxy/Caddyfile`.

Bring up the VPS controller with:

```bash
docker compose -f docker-compose.yml -f docker-compose.hostinger.yml up -d --force-recreate
```

## Trigger model

Zaadcore uses the Jenkins git plugin's built-in `notifyCommit` endpoint instead of the Jenkins GitHub plugin stack.

GitHub pushes notify Jenkins at URLs like:

- `https://admin.zaadcore.cloud/jenkins/git/notifyCommit?url=https://github.com/zaadcore/zd_cloud.git`
- `https://admin.zaadcore.cloud/jenkins/git/notifyCommit?url=https://github.com/zaadcore/zaadcore_website.git`
- `https://admin.zaadcore.cloud/jenkins/git/notifyCommit?url=https://github.com/zaadcore/basil-retail-cms.git`
- `https://admin.zaadcore.cloud/jenkins/git/notifyCommit?url=https://github.com/biasretail-cyber/BiasRetailWeb.git`

That endpoint schedules SCM polling immediately for matching jobs. Because of that, the Job DSL still keeps `scm('H/5 * * * *')` on each job. Do not remove the SCM polling trigger unless you also change the trigger mechanism.

The controller must run with:

- `JENKINS_GIT_NOTIFY_ACCESS_CONTROL=disabled-for-polling`

That value is passed into `JAVA_OPTS` in `docker-compose.yml` so GitHub can hit `notifyCommit` without a Jenkins API token.

## Syncing GitHub webhooks

After the public Jenkins URL is reachable, register or refresh the GitHub hooks with:

```bash
JENKINS_PUBLIC_URL=https://admin.zaadcore.cloud/jenkins infra/jenkins/bin/sync-github-webhooks.sh
```

The script is safe to rerun. It updates existing matching hooks in place.

## Daily workflow

1. Commit and push to the GitHub repo Jenkins tracks.
2. GitHub sends a push webhook to Jenkins.
3. Jenkins polls the matching remote repo immediately.
4. Jenkins loads the repo's `Jenkinsfile` from GitHub and runs the pipeline.
5. Deploy steps use the seeded `zaadcore-vps-ssh` credential.

Important: Jenkins does not read your local unpushed checkout. If a commit is only on your machine, Jenkins cannot see it.

## Seeded credentials

- `zaadcore-root-github-https` — GitHub HTTPS checkout for the monorepo
- `zaadcore-landing-github-https` — GitHub HTTPS checkout for the landing repo
- `zaadcore-root-github-https` — reused by the Basil CMS repo checkout unless `BASIL_RETAIL_CMS_CREDENTIALS_ID` overrides it
- `zaadcore-vps-ssh` — VPS deploy key, seeded from the mounted file at `/run/jenkins-secrets/zaadcore_vps_ed25519`

Keep real values in `.env` or mounted files only. Do not hardcode secrets in `casc.yaml`.