# 6. Requirements

Priorities use **MoSCoW**: **M**ust, **S**hould, **C**ould. Each requirement points to the acceptance test (AT) that proves it (chapter 17) and to the audit finding (F1–F7) it closes.

## 6.1 Platform capabilities

| ID | Requirement | Prio | Finding | Test |
|---|---|---|---|---|
| FR-01 | The platform runs containerised workloads on Red Hat OpenShift 5, installed declaratively (install-config + agent-config in Git). | M | – | AT-01 |
| FR-02 | All lab names resolve through one authoritative DNS: `api`, `api-int` and `*.apps` for the cluster, A and PTR for every VM. | M | – | AT-01 |
| FR-03 | Source code and configuration live in a private Git server (Gitea) with protected branches and pull-request review. | M | F3 | AT-08 |
| FR-04 | Container images are stored in a private registry (Harbor) with projects per squad and robot accounts for automation. | M | F4 | AT-05 |
| FR-05 | Every commit to an application triggers a pipeline: test, build, scan, sign, push, update the manifest. | M | F3, F4 | AT-04 |
| FR-06 | Platform and application state is applied from Git by Argo CD (OpenShift GitOps); drift is detected and reported. | M | F3 | AT-07 |
| FR-07 | Three environments (dev, staging, prod) with promotion by pull request; prod sync is manual and approved. | M | F3 | AT-08 |
| FR-08 | Squads get self-service namespaces created from Git, with quotas, limits and default network policies. | M | F5 | AT-10 |
| FR-09 | Persistent storage is provided dynamically (LVM Storage) with snapshot support. | M | F2 | AT-13 |
| FR-10 | Service-to-service traffic of the banking app goes through a service mesh (OpenShift Service Mesh 3). | S | F5 | AT-11 |
| FR-11 | Developers can see logs, metrics and alerts of their own applications only. | S | F6 | AT-12 |
| FR-12 | The cluster can be upgraded from Git-tracked configuration with a documented procedure. | S | – | AT-16 |

## 6.2 Security

| ID | Requirement | Prio | Finding | Test |
|---|---|---|---|---|
| SEC-01 | Humans log in with named IdM accounts (LDAPS). The `kubeadmin` user is removed after setup. | M | F1 | AT-02, AT-03 |
| SEC-02 | Permissions come from IdM groups synchronised into OpenShift; no permission is granted to an individual user. | M | F1 | AT-02 |
| SEC-03 | A break-glass account exists, is stored offline, and its use raises an alert. | S | F1 | AT-03 |
| SEC-04 | All endpoints (API, console, apps, Gitea, Harbor, OpenBao) use certificates from the internal CA; no self-signed default certificates remain. | M | – | AT-01 |
| SEC-05 | Images with **critical** vulnerabilities are blocked by the pipeline, and Harbor refuses to serve them. | M | F4 | AT-05 |
| SEC-06 | Only images signed by the pipeline key run in `orvane-*` namespaces (sigstore `ImagePolicy`). | M | F4 | AT-06 |
| SEC-07 | Each application namespace starts with **default deny** for ingress and egress; flows are allowed explicitly. | M | F5 | AT-10 |
| SEC-08 | Mesh traffic uses **mTLS STRICT** and `AuthorizationPolicy` per service. | S | F5 | AT-11 |
| SEC-09 | Workloads run with the `restricted-v2` SCC; no privileged containers in application namespaces. | M | F5 | AT-10 |
| SEC-10 | Secrets are stored in OpenBao and synchronised by External Secrets; no secret value is committed to Git. | M | F7 | AT-09 |
| SEC-11 | etcd is encrypted at rest (AES-GCM). | M | – | AT-15 |
| SEC-12 | API audit logs are collected and kept 30 days in the log store. | M | F1, F6 | AT-12 |
| SEC-13 | A compliance scan (Compliance Operator, CIS profile) runs weekly; results are kept as evidence. | S | – | AT-15 |
| SEC-14 | Git commits to platform repos are signed; branch protection requires review. | C | F3 | AT-08 |

## 6.3 Resilience, backup and recovery

| ID | Requirement | Prio | Finding | Test |
|---|---|---|---|---|
| RES-01 | Application namespaces (resources + volumes) are backed up by OADP: prod **hourly**, others daily. | M | F2 | AT-13 |
| RES-02 | etcd is backed up daily with the OpenShift backup script and copied off the node. | M | F2 | AT-14 |
| RES-03 | Backups land on a **separate** backup VM with its own credentials; the cluster cannot delete them (no delete permission for the backup user). | M | F2 | AT-13 |
| RES-04 | A third copy of backups can be exported offline (laptop disk), giving a 3-2-1 pattern. | S | F2 | – |
| RES-05 | Targets: application **RPO ≤ 1 h**, **RTO ≤ 2 h**; cluster RTO ≤ 4 h (rebuild + restore). | M | F2 | AT-13, AT-14 |
| RES-06 | A restore drill is run and recorded at least once per season of the series (quarterly in real life). | M | F2 | AT-13 |

## 6.4 Observability

| ID | Requirement | Prio | Finding | Test |
|---|---|---|---|---|
| OBS-01 | Platform metrics and **user workload monitoring** are enabled; apps expose `/metrics`. | M | F6 | AT-12 |
| OBS-02 | Alerts are routed by severity: critical → Slack channel + e-mail, warning → Slack. | M | F6 | AT-12 |
| OBS-03 | Application, infrastructure and audit logs are collected by Vector into LokiStack (object storage on the S3 VM). | M | F6 | AT-12 |
| OBS-04 | SLOs are defined for the banking API (availability 99.5 %, p95 latency < 300 ms) with burn-rate alerts. | S | F6 | AT-12 |
| OBS-05 | Mesh traffic is visible in Kiali (topology, mTLS status). | C | F5 | AT-11 |

## 6.5 Operations

| ID | Requirement | Prio | Test |
|---|---|---|---|
| OPS-01 | Every VM and every cluster setting is reproducible from the repository (scripts, Ansible, manifests). | M | AT-01 |
| OPS-02 | Each operational task has a runbook in `docs/runbooks/`. | S | – |
| OPS-03 | Time is synchronised from one NTP source (IdM) on all VMs and the node. | M | AT-01 |
| OPS-04 | Operators use `Manual` install-plan approval on prod-like settings, so upgrades are planned. | S | AT-16 |
| OPS-05 | The cluster survives a laptop shutdown/restart (pending CSRs approved, certificates valid). | M | AT-16 |

## 6.6 Non-functional

| ID | Requirement | Prio |
|---|---|---|
| NFR-01 | Banking API p95 latency < 300 ms at 50 requests/s in the lab. | S |
| NFR-02 | The full stack fits in 64 GB of host RAM with ≥ 8 GB left for the host. | M |
| NFR-03 | etcd disk: 99th percentile `fdatasync` latency < 10 ms (checked with `fio` before install). | M |
| NFR-04 | Each episode starts from the state left by the previous one and ends in a working state. | M |
| NFR-05 | Documentation in English; every diagram has a source file in the repository. | M |
