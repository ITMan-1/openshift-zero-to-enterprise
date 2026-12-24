# 11. Software supply chain and GitOps

![Supply chain](../images/supply-chain.png)

## 11.1 Repositories in Gitea

| Repository | Owner | Content | Protection |
|---|---|---|---|
| `platform/keystone-platform` | Platform team | Argo CD bootstrap, cluster config, operators, RBAC, policies | `main` protected, 1 approval |
| `orvane/banking-app` | Squads | Source code of the 4 services + Dockerfiles + tests | `main` protected, CI must pass |
| `orvane/banking-config` | Squads + SRE | Kustomize overlays: `envs/dev`, `envs/staging`, `envs/prod` | `staging`: 1 approval · `prod`: **2 approvals incl. SRE** |
| `platform/pipelines` | Platform team | Tekton tasks, pipelines, triggers | `main` protected |

Separating **code** and **config** means a pipeline can change dev automatically, while staging and prod change only through reviewed pull requests.

## 11.2 Pipeline stages (Tekton)

| # | Stage | Tool | Fails the run when |
|---|---|---|---|
| 1 | Clone | `git-clone` task | – |
| 2 | Unit tests and lint | `pytest`, `ruff` | Any test fails |
| 3 | Build | Buildah (rootless) | Build error |
| 4 | Scan | Trivy (Harbor scanner, plus a pipeline scan task) | **Critical** CVE with a fix available |
| 5 | Push | Buildah → Harbor `orvane/<service>` | – |
| 6 | Sign and attest | **Tekton Chains** (cosign key from OpenBao) | Signing error |
| 7 | Update dev | Commit image **digest** to `banking-config/envs/dev` | – |
| 8 | Smoke test dev | `curl` health checks after Argo CD sync | Health check fails |

Images are referenced **by digest** (`@sha256:...`), never by `latest`.

## 11.3 Promotion

```text
banking-app (commit) ──pipeline──▶ Harbor (signed digest) ──▶ banking-config/envs/dev     auto-sync
                                                                  │ PR, 1 approval
                                                                  ▼
                                                         envs/staging                 auto-sync
                                                                  │ PR, 2 approvals (incl. SRE)
                                                                  ▼
                                                         envs/prod                    manual sync in Argo CD
```

## 11.4 Argo CD structure

- One **root Application** (app of apps) per cluster: `clusters/sno`.
- **Sync waves:** 0 namespaces and CRDs → 1 operators → 2 operator configuration → 3 RBAC and policies → 4 tenants → 5 applications.
- Platform apps: automated sync with **self-heal** and **prune**.
- `orvane-prod`: automated sync **off**; SRE syncs after the pull request is merged.
- Argo CD RBAC from IdM groups: platform admins (all), SRE (sync all), squads (sync dev only), auditors (read-only).

## 11.5 Admission controls

| Control | Where | Effect |
|---|---|---|
| Signature verification | `ImagePolicy` in `orvane-*` namespaces (sigstore, public key) | Unsigned or wrongly signed image is not pulled |
| Registry allow-list | `image.config` `allowedRegistriesForImport` + policy | Only Harbor and Red Hat registries |
| Harbor CVE policy | Project setting "prevent vulnerable images" (critical) | Harbor refuses to serve the image |
| SCC | `restricted-v2` | No root, no privilege escalation, no host access |

# 12. Environments, tenancy and the application

## 12.1 Namespaces

| Namespace | Purpose | Quota (CPU / memory) |
|---|---|---|
| `orvane-dev` | Squads' integration environment | 2 cores / 4 Gi |
| `orvane-staging` | Pre-production, same config shape as prod | 2 cores / 4 Gi |
| `orvane-prod` | "Production" | 3 cores / 6 Gi |
| `orvane-cicd` | Tekton pipelines and triggers | 4 cores / 6 Gi |
| `istio-system`, `istio-cni`, `orvane-gateway` | Service mesh control plane and ingress gateway | – |
| `openshift-*` | Platform operators | – |

Every `orvane-*` namespace is created from a **tenant template** in Git with: `ResourceQuota`, `LimitRange`, default-deny `NetworkPolicy` (ingress and egress), allow-DNS, allow-from-ingress-gateway, allow-monitoring, mesh enrolment label, RBAC bindings, `ImagePolicy`, External Secrets `SecretStore`.

## 12.2 Orvane Online Banking

![Application architecture](../images/application.png)

| Service | Language | Talks to | Data |
|---|---|---|---|
| `web-portal` | Python (FastAPI + Jinja) | accounts, payments | – |
| `accounts-service` | Python (FastAPI) | PostgreSQL | customers, accounts, balances |
| `payments-service` | Python (FastAPI) | accounts, notifications, PostgreSQL | transfers |
| `notification-service` | Python (FastAPI) | – | sends e-mail via Mailpit |
| `postgres` | PostgreSQL 16 (StatefulSet, LVMS volume) | – | databases `accounts`, `payments` |

Every service exposes `/healthz`, `/readyz` and `/metrics`, logs JSON to stdout, and reads configuration from ConfigMaps and secrets from External Secrets.

**Demo story used in the videos:** a customer logs in, sees two accounts, makes an instant transfer, and receives an e-mail. Then things break on purpose: a bad release, a crashed pod, a blocked flow, a deleted namespace, a lost etcd.

## 12.3 Traffic and mesh policies

| Source | Destination | Allowed | Enforced by |
|---|---|---|---|
| Internet (laptop) | `web-portal` | yes, via Route → ingress gateway | Route (passthrough), Gateway, VirtualService |
| `web-portal` | `accounts`, `payments` | yes | AuthorizationPolicy + NetworkPolicy |
| `payments` | `accounts`, `notifications` | yes | AuthorizationPolicy + NetworkPolicy |
| `accounts`, `payments` | `postgres` | yes | NetworkPolicy (TCP 5432) |
| `web-portal` | `postgres` | **no** | NetworkPolicy + AuthorizationPolicy |
| Any other namespace | any `orvane-*` service | **no** | Default deny |

Mesh settings: `PeerAuthentication` **STRICT** in all `orvane-*` namespaces; retries and timeouts on payments; a canary release (90/10) of `payments-service` in staging during the series.
