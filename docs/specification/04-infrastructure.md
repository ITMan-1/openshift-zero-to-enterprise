# 8. Infrastructure, network and DNS

## 8.1 The laptop

| Item | Minimum | Recommended |
|---|---|---|
| CPU | x86-64, 8 cores / 16 threads, VT-x/AMD-V | 12+ cores |
| RAM | 64 GB | 96 GB |
| Disk | 1 TB NVMe SSD (thin-provisioned VM disks) | 2 TB NVMe |
| Host OS | Windows 11 or Linux | – |
| Hypervisor | VMware Workstation Pro (free for personal and commercial use) | – |
| Nested virtualisation | Not needed | – |

## 8.2 VMware network

All VMs use **VMnet8 (NAT)**, which gives Internet access for installation and updates.

| Setting | Value |
|---|---|
| Subnet | `192.168.163.0/24` |
| Gateway / VMware DNS | `192.168.163.2` |
| VMware DHCP range | `.128–.254` (left untouched for other labs) |
| KEYSTONE static range | **`.20–.39`**, outside the DHCP pool |
| Host adapter (laptop) | `192.168.163.1` |

> **Why .20–.39:** static addresses inside the DHCP range can be handed to another VM and break the cluster. The Kubernetes lab from the companion repository keeps `.128–.131`; both labs can run side by side.

## 8.3 IP plan and sizing

| Host (FQDN `*.orvane.internal`) | IP | OS | vCPU | RAM | Disk | Role |
|---|---|---|---|---|---|---|
| `bastion` | .20 | RHEL 10 | 2 | 2 GB | 60 GB | Admin entry, installer, Ansible, Mailpit, etcd backup relay |
| `idm` | .21 | RHEL 10 | 2 | 3 GB | 40 GB | IdM: LDAP, Kerberos, DNS, CA + ACME, NTP |
| `vault` | .22 | RHEL 10 | 1 | 1 GB | 20 GB | OpenBao secrets manager |
| `git` | .23 | RHEL 10 | 2 | 2 GB | 40 GB | Gitea |
| `registry` | .24 | Ubuntu 24.04 | 2 | 4 GB | 120 GB | Harbor + Trivy |
| `s3` | .25 | RHEL 10 | 2 | 2 GB | 150 GB | SeaweedFS S3 (Loki, artifacts) |
| `backup` | .26 | RHEL 10 | 2 | 2 GB | 200 GB | SeaweedFS S3 backup vault |
| `master-0.sno` | .30 | RHCOS 10 | 12 | 36 GB | 150 GB + 150 GB | OpenShift single node; 2nd disk for LVM Storage |
| **Total** | | | **25** | **52 GB** | ~1 TB thin | Host keeps ~12 GB |

vCPUs are over-committed (the host has 16 threads); this is normal for a lab.

### Which VMs must run, per season

| Season | Running VMs | RAM |
|---|---|---|
| 1. Foundations | bastion, idm, vault, git, registry, s3 | 14 GB |
| 2–4. OpenShift, GitOps, app | all except backup | 50 GB |
| 5. Operate and protect | all | 52 GB |

## 8.4 DNS (authoritative on IdM)

Zone `orvane.internal`, forwarder `192.168.163.2`. Reverse zone `163.168.192.in-addr.arpa`.

| Record | Type | Value | Used by |
|---|---|---|---|
| `bastion` `idm` `vault` `git` `registry` `s3` `backup` | A + PTR | .20 – .26 | Everything |
| `master-0.sno` | A + PTR | .30 | Node |
| `api.sno` | A | .30 | `oc`, kubelet, clients |
| `api-int.sno` | A | .30 | Internal API access |
| `*.apps.sno` | A | .30 | Console, OAuth, Routes, apps |
| `bank.apps.sno` | covered by wildcard | .30 | Orvane Online Banking |

> **Common mistake:** a wildcard such as `*.orvane.internal` is **not** what OpenShift needs. It needs `api.<cluster>.<domain>`, `api-int.<cluster>.<domain>` and `*.apps.<cluster>.<domain>`.

## 8.5 OpenShift networks

| Network | CIDR | Owner |
|---|---|---|
| Machine network | `192.168.163.0/24` | VMware NAT |
| Cluster (Pod) network | `10.128.0.0/14`, host prefix `/23` | OVN-Kubernetes |
| Service network | `172.30.0.0/16` | Kubernetes API |
| OVN internal join / transit | `100.64.0.0/16`, `100.88.0.0/16` (defaults) | OVN-Kubernetes, must not overlap anything else |

The Pod and Service networks are **virtual** (overlay): they are never created as VMware networks.

## 8.6 Flow and port matrix

| From | To | Port | Purpose |
|---|---|---|---|
| Laptop, bastion | `api.sno` | 6443/tcp | Kubernetes API |
| Laptop, bastion | `*.apps.sno` | 443/tcp (80 → 443) | Console, OAuth, apps |
| Node | `idm` | 636/tcp, 88/tcp+udp, 53/tcp+udp, 123/udp | LDAPS, Kerberos, DNS, NTP |
| Node | `idm` | 443/tcp | ACME (cert-manager) |
| Node | `registry` | 443/tcp | Image pull and push |
| Node | `git` | 443/tcp | Argo CD and Tekton |
| `git` | `*.apps.sno` | 443/tcp | Webhook to Tekton |
| Node | `vault` | 8200/tcp | External Secrets |
| Node | `s3` | 8333/tcp (HTTPS) | Loki object storage |
| Node | `backup` | 8333/tcp (HTTPS) | OADP |
| Node | `bastion` | 22/tcp | etcd backup copy |
| Node | `bastion` | 1025/tcp | SMTP to Mailpit |
| Laptop | `bastion` | 22/tcp, 8025/tcp | SSH, Mailpit UI |
| Laptop | VMs | 443/tcp | Gitea, Harbor, IdM, OpenBao UIs |
| Installer (bastion) | node | 22/tcp, 8090/tcp | Agent-based install monitoring |
| Node | Internet (via NAT) | 443/tcp | Release images, operators, Red Hat registries |

Grafana, Prometheus and Alertmanager are **not** reached on their own ports: they are exposed through Routes on 443.

## 8.7 Install method

OpenShift is installed with the **Agent-based Installer**, run from the bastion:

1. `install-config.yaml` (cluster `sno`, base domain `orvane.internal`, `platform: none`, one control-plane replica, zero workers, networks above, pull secret, SSH key, IdM CA in `additionalTrustBundle`).
2. `agent-config.yaml` (rendezvous IP `.30`, static IP with NMState, `additionalNTPSources: idm.orvane.internal`, root device hint).
3. `openshift-install agent create image` → `agent.x86_64.iso`, booted by the `sno` VM.
4. `openshift-install agent wait-for install-complete`.

Templates live in `openshift/install/`. The Assisted Installer (web) is the fallback if the agent ISO fails.

> **Lab rule:** leave the cluster **running for the first 24 hours** after installation so the initial certificates rotate. After that, shutting the laptop down is fine; on restart, approve pending CSRs (`oc get csr`).
