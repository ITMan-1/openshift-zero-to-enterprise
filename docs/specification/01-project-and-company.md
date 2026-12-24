# 1. Executive summary

**Project KEYSTONE** builds, from an empty laptop, the platform a regulated bank would expect from its platform team. The bank is fictional; everything else is real. It uses real products, real addresses, real certificates, real pipelines, real backups and real failure drills. It is designed to be built live, episode by episode, on YouTube, with every file published on GitHub.

**The idea in one sentence:** take *Orvane Bank*, a fictional mid-size digital bank that fails its last IT audit, and give it a secure, automated and observable **OpenShift platform** in five steps: build → automate → deploy → observe → protect.

| | |
|---|---|
| **Client (fictional)** | Orvane Bank, retail digital bank |
| **Programme** | Project KEYSTONE: platform modernisation |
| **Platform** | Red Hat OpenShift 5 on a single node (SNO), on VMware Workstation |
| **Around it** | Red Hat IdM (LDAP, DNS, CA, NTP), Gitea, Harbor, OpenBao, S3 object storage, backup vault |
| **Inside it** | OpenShift GitOps, Pipelines, Service Mesh 3, cert-manager, External Secrets, LVM Storage, Logging 6 (Loki), monitoring, OADP |
| **Workload** | *Orvane Online Banking*: web portal + accounts, payments and notifications services + PostgreSQL |
| **Hardware** | One x86 laptop, 64 GB RAM, 1 TB NVMe |
| **Deliverables** | This specification, a public GitHub repository, ~28 videos, a final architecture review |

**What makes it different from a tutorial:** every component exists because a *requirement* asks for it (chapter 6). Every requirement has an *acceptance test* (chapter 17). Every simplification made to fit on a laptop is named, with its production equivalent (section 7.5).

# 2. The company case: Orvane Bank

> Orvane Bank is a **fictional** company created for training. Any resemblance to a real bank is coincidental. Figures are illustrative.

## 2.1 Profile

| Item | Value |
|---|---|
| Business | Digital retail bank: current accounts, cards, instant transfers, savings |
| Customers | ~1.2 million, 70 % of them mobile-first |
| Staff | ~900, of which ~120 in IT (6 product squads, 1 ops team, 1 security team) |
| Channels | Web banking, mobile apps, partner APIs (open banking) |
| Peak load | Salary days and Black Friday: 5× the normal transaction rate |
| Regulation | Supervised bank; must prove operational resilience, security of payment data and protection of personal data |

## 2.2 Situation today

- **~140 VMs** built by hand; configuration differs from one server to the next.
- **Monthly releases** with a weekend outage window; a failed release is rolled back by restoring VM snapshots.
- **Shared admin accounts** on servers; no link between people and actions.
- **No central logs**: incident analysis means connecting to servers one by one.
- **Backups exist but have never been restored** in a test.
- **Container images** are built on developer laptops and pulled from the Internet without scanning.
- Monitoring is limited to "is the server up", so customers often report outages before the bank sees them.

## 2.3 The trigger: the audit

The last internal audit and the supervisor's review raised **seven findings**. KEYSTONE answers each one.

| # | Finding | KEYSTONE answer |
|---|---|---|
| F1 | Privileged access is shared and not traceable | Central identity (IdM), named accounts, RBAC from groups, audit logs |
| F2 | No proof that backups can be restored | OADP + etcd backups to a separate vault, quarterly restore drills |
| F3 | Changes are not reviewed or traceable | GitOps: every change is a reviewed pull request; production sync is approved |
| F4 | Software of unknown origin runs in production | Private registry, vulnerability scanning, image signing and signature verification |
| F5 | Network is flat: any server can reach any other | Default-deny network policies, service mesh mTLS and authorisation |
| F6 | Incidents are detected by customers | Metrics, logs, alerts with routing to on-call, SLOs |
| F7 | Secrets are stored in scripts and wikis | Secrets manager (OpenBao) + External Secrets; nothing secret in Git |

## 2.4 Regulatory drivers (inspiration, not certification)

KEYSTONE is **inspired by** the controls that banks typically map to operational-resilience rules (such as the EU *Digital Operational Resilience Act*), card-data security standards (*PCI DSS*) and personal-data protection (*GDPR*). The lab does not claim compliance with any of them; it shows the technical building blocks an auditor expects to see.

| Driver theme | What the platform must show |
|---|---|
| ICT risk management | Inventory, documented architecture, decisions (ADRs) |
| Resilience testing | Tested backup and restore, documented RPO/RTO, DR drills |
| Incident management | Detection, alerting, logs kept and searchable |
| Access control | Least privilege, named accounts, reviewable permissions |
| Change management | Every change reviewed, traceable to a person and a commit |
| Data protection | Encryption in transit (TLS, mTLS) and at rest (etcd encryption), segmentation |

# 3. Objectives and success metrics

## 3.1 Business objectives

1. **Release weekly, then daily**, without an outage window.
2. **Detect incidents before customers do.**
3. **Close the seven audit findings** with evidence.
4. **Restore any application in under 2 hours**, and prove it.

## 3.2 Measurable targets (lab)

| Metric | Today (fictional) | Target |
|---|---|---|
| Lead time from commit to dev | days | **< 15 min** |
| Deployment frequency (staging) | monthly | **on every merge** |
| Production change approval | e-mail | **pull request with 2 approvers** |
| Mean time to detect a crashed service | hours | **< 5 min** |
| Application restore (RTO) | unknown | **< 2 h**, tested |
| Data loss on restore (RPO) | unknown | **< 1 h** for application data |
| Critical CVEs in running images | unknown | **0** (pipeline blocks them) |
| Shared admin accounts | many | **0** (kubeadmin removed) |

## 3.3 Learning objectives (for viewers)

By the end of the series a viewer can design, install and operate the platform, explain every decision, and defend it in an architecture review or a job interview.

# 4. Stakeholders and personas

| Persona | IdM group | Needs from the platform |
|---|---|---|
| **CIO** (sponsor) | – | Faster releases, fewer outages, audit closed |
| **CISO / security team** | `sec-team` | Traceability, least privilege, scanning, signed images, audit logs |
| **Platform team** (owner) | `ocp-platform-admins` | Everything as code, upgradeable, documented |
| **SRE / operations** | `ocp-sre` | Dashboards, alerts, runbooks, backup and restore |
| **Payments squad** | `dev-payments` | Self-service namespaces, pipelines, logs of their apps |
| **Accounts squad** | `dev-accounts` | Same, isolated from other squads |
| **Auditors** | `auditors` | Read-only access to configuration, history and evidence |
| **Customers** | – | A fast and available banking site |

## 4.1 Responsibilities (RACI)

| Activity | Platform | SRE | Security | Squads | Auditors |
|---|---|---|---|---|---|
| Cluster installation and upgrades | **R/A** | C | C | I | I |
| Platform configuration in Git | **R/A** | C | C | I | I |
| Application deployment (dev, staging) | C | I | I | **R/A** | I |
| Production deployment approval | A | **R** | C | R | I |
| Security policies (RBAC, SCC, policies) | R | I | **A** | I | I |
| Alerts and on-call | C | **R/A** | I | C | I |
| Backup and restore drills | R | **A** | C | I | I |
| Evidence for audit | R | R | **A** | I | C |

R: responsible, A: accountable, C: consulted, I: informed.

# 5. Scope

## 5.1 In scope

- Lab infrastructure on one laptop: VMware networks, 8 VMs, DNS, NTP, PKI, identity.
- OpenShift 5 single-node cluster installed with the Agent-based Installer.
- Platform services: GitOps, CI pipelines, registry, secrets, certificates, storage, service mesh, monitoring, logging, backup.
- Multi-environment delivery (dev, staging, prod) for one banking application.
- Security controls mapped to the audit findings.
- Backup, restore and DR drills; one cluster upgrade.
- Documentation: this specification, ADRs, runbooks, acceptance tests, videos.

## 5.2 Out of scope

- Real customer data, real payment networks or card processing.
- High availability of the cluster (one node by design; see 7.5).
- Multi-site disaster recovery (described as the production target only).
- Commercial security products (Red Hat Advanced Cluster Security is optional, chapter 13).
- Mobile apps; only the web portal is built.

## 5.3 Assumptions

- The laptop has an x86-64 CPU with at least 8 cores / 16 threads, **64 GB RAM** and a **1 TB NVMe SSD**.
- The host runs Windows 11 or Linux with **VMware Workstation Pro**.
- The author has a Red Hat account: **OpenShift 60-day self-supported trial** and the **no-cost Red Hat Developer Subscription for Individuals** for RHEL.
- Internet access through the VMware NAT network (connected installation, not disconnected).

## 5.4 Constraints

| Constraint | Consequence |
|---|---|
| 64 GB RAM for everything | SNO gets 36 GB; small VMs; heavy add-ons optional |
| One node | No HA; etcd single member; upgrades cause a short outage |
| 60-day trial | Record OpenShift episodes within the window; everything as code to rebuild quickly |
| Laptop disk | NVMe required; etcd latency checked before install |
| Video format | Each step must be explainable in 15–30 minutes and leave a working state |
