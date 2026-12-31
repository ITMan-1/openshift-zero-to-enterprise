<p align="center"><img src="docs/images/banner.png" alt="OpenShift Zero to Enterprise: Project KEYSTONE" width="100%"></p>

<p align="center">
  <a href="https://github.com/ITMan-1/openshift-zero-to-enterprise/actions/workflows/validate.yml"><img src="https://github.com/ITMan-1/openshift-zero-to-enterprise/actions/workflows/validate.yml/badge.svg" alt="validate"></a>
  <img src="https://img.shields.io/badge/OpenShift-5.0%20SNO-EE0000?logo=redhatopenshift&logoColor=white" alt="OpenShift 5">
  <img src="https://img.shields.io/badge/RHEL-10%20%2B%20IdM-EE0000?logo=redhat&logoColor=white" alt="RHEL 10">
  <img src="https://img.shields.io/badge/GitOps-Argo%20CD-151515?logo=argo&logoColor=white" alt="Argo CD">
  <img src="https://img.shields.io/badge/CI-Tekton%20Chains-151515?logo=tekton&logoColor=white" alt="Tekton">
  <img src="https://img.shields.io/badge/mesh-Service%20Mesh%203-151515?logo=istio&logoColor=white" alt="Istio">
  <img src="https://img.shields.io/badge/series-30%20episodes-EE0000?logo=youtube&logoColor=white" alt="YouTube series">
  <img src="https://img.shields.io/badge/license-MIT-151515" alt="MIT">
</p>

<h3 align="center">A fictional bank failed its IT audit. With one laptop, we build the platform it needs,<br>and record every step.</h3>

---

## The project

**Orvane Bank** (fictional) runs 140 hand-built VMs, releases once a month with an outage, has shared admin accounts, untested backups and unscanned images. Its audit raised **seven findings**. **Project KEYSTONE** answers each one with a real **Red Hat OpenShift 5** platform built on a single laptop, documented like a real engagement:

| | |
|---|---|
| 📘 **Specification (cahier des charges)** | [PDF, 50 pages](docs/pdf/KEYSTONE_Platform_Specification.pdf) · [Markdown chapters](docs/specification/) |
| 🧭 **Requirements** | 47 requirements with IDs, priorities, audit findings and acceptance tests ([chapter 6](docs/specification/02-requirements.md)) |
| 🏛️ **Decisions** | [11 architecture decision records](docs/adr/) |
| 🎬 **Video series** | [30 episodes in 6 seasons](docs/episodes/README.md) |
| ✅ **Proof** | [16 acceptance tests](tests/acceptance/README.md) |
| 🔗 **Traceability** | Finding → requirement → acceptance test → episode, cross-checked on every push by [`tools/check-traceability.py`](tools/check-traceability.py) |

## Target architecture

<p align="center"><img src="docs/images/target-architecture.png" alt="KEYSTONE target architecture with numbered flows" width="100%"></p>

| Audit finding | What KEYSTONE builds |
|---|---|
| F1 Shared, untraceable admin access | Red Hat IdM, LDAPS login, group-based RBAC, kubeadmin removed, audit logs |
| F2 Backups never restored | OADP + etcd backups to a separate vault, recorded restore drills |
| F3 Unreviewed changes | GitOps with Argo CD, promotion by pull request, manual prod sync |
| F4 Software of unknown origin | Harbor + Trivy CVE gate, Tekton Chains signing, sigstore `ImagePolicy` |
| F5 Flat network | Default-deny network policies, Service Mesh 3 mTLS STRICT + authorisation |
| F6 Customers detect incidents | User workload monitoring, SLO alerts to Slack, Logging 6 with LokiStack |
| F7 Secrets in scripts | OpenBao + External Secrets, nothing secret in Git |

## The lab

| Host | IP | Role |
|---|---|---|
| `bastion` | 192.168.163.20 | oc, installer, Ansible, Mailpit |
| `idm` | .21 | Red Hat IdM: LDAP, DNS, CA + ACME, NTP |
| `vault` | .22 | OpenBao |
| `git` | .23 | Gitea |
| `registry` | .24 | Harbor + Trivy |
| `s3` | .25 | SeaweedFS S3 (Loki) |
| `backup` | .26 | SeaweedFS S3 backup vault |
| `master-0.sno` | .30 | OpenShift 5 single node · `api`, `api-int`, `*.apps.sno.orvane.internal` |

**Laptop:** x86-64, 8 cores / 16 threads, **64 GB RAM**, 1 TB NVMe, VMware Workstation Pro. Full sizing and the port matrix: [chapter 8](docs/specification/04-infrastructure.md).

## The series

<p align="center"><img src="docs/images/roadmap.png" alt="Series roadmap" width="100%"></p>

Every episode ends with a working state, an acceptance test and a Git tag (`epXX-done`), so you can follow along or jump in at any point.

## Repository

```text
docs/          specification · pdf · images · adr · episodes · runbooks
infra/         inventory, IdM, bastion, vault, git, registry, s3, backup
openshift/     install-config and agent-config templates
gitops/        bootstrap · clusters/sno · platform · tenants
pipelines/     Tekton tasks, pipelines, triggers
apps/          Orvane Online Banking (4 services)
tests/         acceptance tests AT-01 … AT-16
tools/         checks run by CI: traceability of the specification, documentation links
```

Folders fill up episode by episode; each README says which episode builds it.

## Author

**Ismail AIT ZAID** · Red Hat Certified Architect (RHCA) · CKA · CKS · Cloud & Platform Architect and trainer

[Website](https://www.ismailaitzaid.com/en/) · [LinkedIn](https://www.linkedin.com/in/ismail-ait-zaid) · [OpenShift GitOps Platform](https://github.com/ITMan-1/openshift-gitops-platform) · [Kubernetes On-Prem Platform Lab](https://github.com/ITMan-1/kubernetes-onprem-platform-lab)

> Orvane Bank and Project KEYSTONE are fictional and made for training. Product names belong to their owners. This lab claims no regulatory compliance and is not affiliated with or endorsed by Red Hat.

## License

[MIT](LICENSE)
