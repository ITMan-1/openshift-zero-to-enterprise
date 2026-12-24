# 7. Target architecture

![KEYSTONE target architecture](../images/target-architecture.png)

## 7.1 Architecture principles

| # | Principle | Consequence in the design |
|---|---|---|
| P1 | **Git is the only way to change the platform** | Argo CD applies platform and apps; manual `oc apply` is for break-fix only and is reverted by sync |
| P2 | **Identity first** | IdM is built before anything else; every service authenticates against it |
| P3 | **Trust is explicit** | One internal CA; every endpoint has a certificate from it; every client trusts only it |
| P4 | **Deny by default** | Network policies, mesh authorisation, SCC `restricted-v2`, least-privilege RBAC |
| P5 | **Build once, promote the same image** | dev, staging and prod run the same signed digest; only configuration changes |
| P6 | **Backups live elsewhere** | Backup data is on a separate VM with credentials the cluster cannot use to delete |
| P7 | **Observable by design** | Every component exports metrics and logs from day one |
| P8 | **Upstream products, supported paths** | Red Hat operators where they exist; open-source projects with an active community otherwise |

## 7.2 Logical view

The platform has four zones on the lab network `192.168.163.0/24`:

1. **Foundation services** (VMs): IdM, bastion, OpenBao.
2. **Delivery services** (VMs): Gitea, Harbor.
3. **Data services** (VMs): S3 object storage, backup vault.
4. **The OpenShift node**, which runs the control plane, the platform operators and the banking application.

Inside OpenShift, platform capabilities are installed as **operators** and configured from Git:

| Layer | Capability | Product (operator) |
|---|---|---|
| Delivery | GitOps | Red Hat OpenShift GitOps (Argo CD) |
| | CI | Red Hat OpenShift Pipelines (Tekton, Tekton Chains) |
| Security | Certificates | cert-manager Operator for Red Hat OpenShift |
| | Secrets | External Secrets Operator for Red Hat OpenShift |
| | Compliance | Compliance Operator |
| | Image signatures | `ClusterImagePolicy` / `ImagePolicy` (sigstore, built in) |
| Traffic | Ingress | OpenShift Router (HAProxy) |
| | Service mesh | Red Hat OpenShift Service Mesh 3 (Istio) + Kiali |
| Data | Block storage | LVM Storage (LVMS) |
| | Backup | OADP (Velero + Kopia) |
| Observability | Metrics, alerts | Cluster monitoring + user workload monitoring |
| | Logs | Red Hat OpenShift Logging 6 (Vector) + Loki Operator (LokiStack) + Cluster Observability Operator (console UI) |

## 7.3 End-to-end flows

The numbers match the diagram.

| # | Flow | From → to | Protocol |
|---|---|---|---|
| 1 | Developer pushes code | Laptop → Gitea (app repo) | HTTPS 443 / SSH 22 |
| 2 | Webhook starts the pipeline | Gitea → Tekton EventListener Route | HTTPS 443 |
| 3 | Pipeline clones, tests, builds, scans | Tekton → Gitea, Harbor (Trivy) | HTTPS 443 |
| 4 | Image pushed and **signed** (Tekton Chains, cosign) | Tekton → Harbor | HTTPS 443 |
| 5 | Pipeline updates the image digest in the **config repo** (dev) | Tekton → Gitea | HTTPS 443 |
| 6 | Argo CD detects the change and syncs | Argo CD ↔ Gitea, Kubernetes API | HTTPS 443 / 6443 |
| 7 | Node pulls the image; CRI-O verifies the signature | OpenShift → Harbor | HTTPS 443 |
| 8 | Promotion to staging and prod by **pull request** (2 approvals; prod sync manual) | Squad → Gitea → Argo CD | HTTPS 443 |
| 9 | Customer traffic: Route (passthrough) → Istio ingress gateway → web → services (mTLS) | Browser → `*.apps` | HTTPS 443 |
| 10 | Users and admins authenticate | OpenShift OAuth → IdM | LDAPS 636 |
| 11 | Metrics and alerts | Prometheus → Alertmanager → Slack / Mailpit | HTTPS / SMTP 1025 |
| 12 | Logs (app, infra, audit) | Vector → LokiStack → S3 VM | HTTPS / S3 |
| 13 | Application backups | OADP → backup VM (S3) | S3 over HTTPS |
| 14 | etcd backups | Node → bastion → backup VM | SSH / S3 |
| 15 | Secrets | External Secrets → OpenBao | HTTPS 8200 |
| 16 | Certificates | cert-manager → IdM ACME | HTTPS 443 |

## 7.4 Component catalogue

| Component | Product and version line | Runs on | Why this product |
|---|---|---|---|
| Container platform | Red Hat OpenShift **5.0** (Kubernetes 1.36, RHCOS 10) | VM `sno` | Enterprise Kubernetes, the RHCA target platform |
| Identity, DNS, CA, NTP | Red Hat **IdM** (FreeIPA) on RHEL 10 | VM `idm` | One supported service for LDAP, Kerberos, DNS, PKI and ACME |
| Bastion | RHEL 10: `oc`, `openshift-install`, Ansible, Mailpit | VM `bastion` | Single admin entry point; runs the installer |
| Secrets manager | **OpenBao** (open-source Vault fork, Vault API) | VM `vault` | Open-source, Vault-compatible for External Secrets |
| Git | **Gitea** | VM `git` | Light, webhooks, branch protection, LDAP login |
| Registry | **Harbor** 2.x with Trivy | VM `registry` (Ubuntu 24.04) | Projects, robot accounts, scanning, cosign signatures, CVE policies |
| Object storage | **SeaweedFS** S3 gateway | VM `s3` | Maintained Apache-2.0 S3 server (MinIO community edition is no longer maintained, see ADR-0007) |
| Backup vault | **SeaweedFS** S3, separate instance | VM `backup` | Isolation of backup data (P6) |
| Notifications | Slack incoming webhook + **Mailpit** SMTP sink | SaaS + bastion | Real chat alert + visible e-mail without a mail server |

## 7.5 Lab versus production

The lab keeps the **shape** of a bank platform and reduces **redundancy**. Every reduction is listed here so the design can be defended.

| Area | Lab (this project) | Production target for Orvane Bank |
|---|---|---|
| Cluster topology | Single-node OpenShift, one etcd member | 3 control-plane + ≥ 3 worker nodes per site, 2 sites |
| Environments | dev, staging, prod as namespaces on one cluster | Separate non-prod and prod clusters, managed by RHACM |
| Network | One VMware NAT network | Separate VLANs: management, cluster, storage, backup, DMZ; firewalls between zones |
| Ingress | Router on the node IP | Load balancers (F5 / HAProxy pair) in a DMZ, WAF |
| Storage | LVM Storage on one virtual disk | OpenShift Data Foundation or enterprise SAN with CSI, replicated |
| Object storage | SeaweedFS on one VM | ODF / Ceph RGW or enterprise S3 with object lock (WORM) |
| Backup | Separate VM, 3rd copy exported by hand | Immutable off-site copies, air-gapped vault |
| Secrets | OpenBao single node, manual unseal | OpenBao/Vault HA cluster with auto-unseal (HSM / KMS) |
| Identity | One IdM server | IdM replicas in each site, or the corporate AD with trust |
| Registry | One Harbor | Harbor HA or Red Hat Quay with geo-replication |
| Security platform | Built-in controls + Compliance Operator | + Red Hat Advanced Cluster Security, SIEM integration |
| Upgrades | In place, short outage | Rolling, canary clusters, EUS / ELC planning |
