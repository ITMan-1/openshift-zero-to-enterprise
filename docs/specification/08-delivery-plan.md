# 16. Delivery plan: the video series

![Series roadmap](../images/roadmap.png)

Each episode has a **start state**, an **end state**, the **requirements** it delivers and the **acceptance tests** it closes. At the end of each episode the repository is tagged (`ep10-done`) so viewers can check out exactly that state.

## Season 0 · The project

| Ep | Title | Delivers |
|---|---|---|
| E00 | Project KEYSTONE: the bank, the audit and the plan | This specification, the architecture, the repository |

## Season 1 · Foundations: build the datacentre (no OpenShift yet)

| Ep | Title | Delivers | Tests |
|---|---|---|---|
| E01 | Laptop and VMware: networks, IP plan, a RHEL 10 golden image | 8.1–8.3, Developer Subscription | – |
| E02 | IdM part 1: install IdM, DNS zones, reverse zone, NTP | FR-02, OPS-03 | AT-01 (DNS) |
| E03 | IdM part 2: users, groups, HBAC, CA, ACME; enrol all VMs | SEC-01/02, SEC-04 | AT-01 (TLS) |
| E04 | The bastion: tools, Ansible inventory, Mailpit | OPS-01 | – |
| E05 | OpenBao: install, TLS, unseal, KV, policies | SEC-10 | – |
| E06 | Gitea: TLS, IdM login, organisations, branch protection | FR-03 | – |
| E07 | Harbor: TLS, IdM login, projects, robot accounts, Trivy, CVE policy | FR-04, SEC-05 | – |
| E08 | Object storage: SeaweedFS S3 and the separate backup vault | RES-03 | – |

## Season 2 · OpenShift 5 on a single node

| Ep | Title | Delivers | Tests |
|---|---|---|---|
| E09 | Preparing SNO: DNS checks, etcd disk test (`fio`), install-config, agent-config | FR-01, NFR-03 | – |
| E10 | Installing OpenShift 5 with the Agent-based Installer | FR-01 | AT-01 |
| E11 | Day 1: IdM login, group sync, RBAC, removing kubeadmin | SEC-01/02/03 | AT-02, AT-03 |
| E12 | Trust and certificates: cluster CA, cert-manager + IdM ACME, API and ingress certificates | SEC-04 | AT-01 |
| E13 | Storage and registry: LVM Storage, snapshots, trusting Harbor | FR-09 | – |
| E14 | Hardening: etcd encryption, NTP MachineConfig, first compliance scan | SEC-11, SEC-13 | AT-15 |

## Season 3 · GitOps and CI

| Ep | Title | Delivers | Tests |
|---|---|---|---|
| E15 | OpenShift GitOps: app of apps, sync waves, the platform from Git | FR-06 | AT-07 |
| E16 | Tenants: namespace template, quotas, default deny, RBAC | FR-08, SEC-07/09 | AT-10 |
| E17 | Secrets: External Secrets + OpenBao Kubernetes auth | SEC-10 | AT-09 |
| E18 | Tekton part 1: clone, test, build, push to Harbor | FR-05 | AT-04 |
| E19 | Tekton part 2: CVE gate, Tekton Chains signing, `ImagePolicy` | SEC-05/06 | AT-05, AT-06 |
| E20 | Promotion dev → staging → prod by pull request; break a release and revert | FR-07 | AT-08 |

## Season 4 · The bank goes live

| Ep | Title | Delivers | Tests |
|---|---|---|---|
| E21 | Orvane Online Banking: services, PostgreSQL, first deployment | 12.2 | AT-04 |
| E22 | Service Mesh 3: install, mTLS STRICT, ingress gateway behind a Route | FR-10, SEC-08 | AT-11 |
| E23 | Mesh policies: AuthorizationPolicy, retries, timeouts, canary | SEC-08 | AT-11 |

## Season 5 · Operate and protect

| Ep | Title | Delivers | Tests |
|---|---|---|---|
| E24 | Monitoring: user workloads, ServiceMonitors, SLOs, alerts to Slack and Mailpit | OBS-01/02/04 | AT-12 |
| E25 | Logging 6: Vector + LokiStack on S3, audit logs, break-glass alert | OBS-03, SEC-12 | AT-12, AT-03 |
| E26 | Backups: OADP schedules, etcd backup, protecting the vault | RES-01/02/03 | – |
| E27 | Disaster drills: delete production, restore it; restore etcd | RES-05/06 | AT-13, AT-14 |
| E28 | Day 2: upgrade OpenShift, laptop restart, operator approvals | FR-12, OPS-04/05 | AT-16 |
| E29 | Finale: architecture review against every requirement | All | All |

**Bonus episodes:** Red Hat Advanced Cluster Security · from SNO to a 3-node compact cluster · the same platform on OKD.

## 16.1 Timeline

The OpenShift trial lasts **60 days**, so Season 1 (no OpenShift needed) is recorded first.

| Weeks | Work |
|---|---|
| 1–3 | Season 0 and Season 1 (E00–E08) |
| 4 | Start the trial; E09–E10 |
| 4–6 | E11–E20 |
| 7–8 | E21–E29 |
| 9 | Spare week (re-takes, bonus) |

## 16.2 Episode template

Every episode follows the same structure, so the series feels like a real project:

1. **Context** (1 min): which requirement and which audit finding.
2. **Design** (2–4 min): the diagram, the decision, the alternative rejected.
3. **Build** (10–20 min): live, from the repository.
4. **Prove it** (2–4 min): run the acceptance test on screen.
5. **Recap** (1 min): what changed, the repository tag, the next episode.

# 17. Acceptance tests

| ID | Test | Pass criterion |
|---|---|---|
| AT-01 | Foundations | All A/PTR records resolve; `api`, `api-int`, `*.apps` resolve to .30; all VMs and the node are NTP-synchronised; every endpoint presents an IdM-issued certificate; the environment rebuilds from the repository |
| AT-02 | Identity and RBAC | `lina.dev` logs in, can edit `orvane-dev`, cannot edit `orvane-staging`; `audit.anne` cannot read Secrets anywhere |
| AT-03 | No shared admin | `kubeadmin` secret absent; using the break-glass kubeconfig raises an alert |
| AT-04 | Lead time | Commit to running in `orvane-dev` in < 15 minutes, without manual steps |
| AT-05 | CVE gate | An image with a fixable critical CVE fails the pipeline and is refused by Harbor |
| AT-06 | Signatures | An unsigned image in `orvane-dev` fails to pull with a signature error; the signed one runs |
| AT-07 | Drift | A manual change to a platform object is reverted by Argo CD within its sync interval |
| AT-08 | Change control | A prod change cannot merge without 2 approvals; prod is not synced until SRE triggers it |
| AT-09 | Secrets | `gitleaks` finds no secret in any repository; rotating a value in OpenBao updates the Kubernetes Secret |
| AT-10 | Segmentation and hardening | `web-portal` → `postgres` is blocked; a new namespace has quota, limits and default deny; a privileged pod is rejected |
| AT-11 | Mesh | A plaintext call from a non-mesh pod fails; `web-portal` → `notification-service` is denied by AuthorizationPolicy; Kiali shows mTLS everywhere |
| AT-12 | Detection | A crash-looping prod pod triggers a Slack message and an e-mail in < 5 min; its logs and the API audit trail are searchable; a squad sees only its namespaces |
| AT-13 | Application restore | `orvane-prod` is deleted and restored from OADP within the RTO, with data no older than the RPO |
| AT-14 | Cluster restore | A daily etcd backup exists off-node; an etcd restore drill completes and is documented |
| AT-15 | Hardening evidence | etcd encryption is active; the latest compliance scan results are stored |
| AT-16 | Day 2 | A minor OpenShift upgrade completes; after a laptop shutdown and restart, the cluster is healthy once pending CSRs are approved |

# 18. Risks and decisions

## 18.1 Risks

| # | Risk | Impact | Mitigation |
|---|---|---|---|
| R1 | Laptop runs out of RAM | Cluster instability | Phased VM plan (8.3), LokiStack `1x.demo`, ACS only as a bonus |
| R2 | OpenShift trial expires mid-series | Recording blocked | Season 1 before the trial, tight timeline, everything as code; OKD as fallback |
| R3 | Versions change during the series | Viewers' results differ | Versions pinned per episode, Git tags, notes in each episode README |
| R4 | Slow disk breaks etcd | API timeouts | NVMe only, `fio` check, no other heavy I/O during installs |
| R5 | Certificates expire while the laptop is off | Cluster does not start | 24-hour rule after install, CSR runbook, avoid leaving the cluster off for weeks |
| R6 | Technology Preview features (IdM ACME) change | Certificate automation fails | Fallback to cert-manager CA issuer (10.1) |
| R7 | A secret leaks into the public repository | Credential exposure | `gitleaks` in CI, lab-only credentials, nothing real |
| R8 | Confusion with a real bank or vendor endorsement | Reputation | Orvane Bank is clearly fictional; no logos of real banks; no claim of compliance or affiliation |

## 18.2 Decisions taken (ADRs)

| ADR | Decision |
|---|---|
| 0001 | Single-node OpenShift on a laptop, with the production target documented |
| 0002 | Agent-based Installer, configuration in Git |
| 0003 | Red Hat IdM as identity, DNS, CA and NTP |
| 0004 | Static addresses `.20–.39` on VMnet8, outside the DHCP pool |
| 0005 | GitOps with separate code and config repositories; prod sync manual |
| 0006 | Tekton Chains signing + sigstore `ImagePolicy` verification |
| 0007 | SeaweedFS for S3 (MinIO community edition no longer maintained) |
| 0008 | OpenBao + External Secrets for secrets |
| 0009 | Logging 6 (Vector + LokiStack) instead of EFK |
| 0010 | OADP + etcd backups to a separate vault |
| 0011 | Route (passthrough) in front of the Istio ingress gateway |

## 18.3 Open decisions

| # | Question | Default until decided |
|---|---|---|
| OD-1 | Grafana Operator or console dashboards only? | Console dashboards; Grafana as a bonus |
| OD-2 | Publish the Gitea repositories as GitHub mirrors? | Yes, for `keystone-platform` and `banking-config` (no secrets) |
| OD-3 | Add Red Hat Advanced Cluster Security? | Bonus episode only |

# 19. Repository

```text
openshift-zero-to-enterprise/
├── README.md
├── docs/
│   ├── specification/        # this document, chapter by chapter
│   ├── pdf/                  # this document as PDF
│   ├── images/               # diagrams
│   ├── adr/                  # architecture decision records
│   ├── episodes/             # one folder per video: goal, steps, commands, test
│   └── runbooks/             # day-2 procedures
├── infra/
│   ├── inventory/            # IP plan, Ansible inventory
│   ├── idm/                  # IdM install, DNS records, users and groups
│   ├── bastion/  vault/  git/  registry/  s3/  backup/
├── openshift/
│   └── install/              # install-config and agent-config templates
├── gitops/
│   ├── bootstrap/            # Argo CD root application
│   ├── clusters/sno/         # app of apps
│   ├── platform/             # operators and their configuration
│   └── tenants/              # orvane-* namespaces
├── pipelines/                # Tekton tasks, pipelines, triggers
├── apps/orvane-banking/      # source of the 4 services
└── tests/acceptance/         # AT-01 … AT-16 as scripts
```

Folders are filled episode by episode; each folder's README says which episode builds it.

# Appendix A · Software and subscriptions

| Software | Licence / access | Notes |
|---|---|---|
| Red Hat OpenShift Container Platform 5 | 60-day self-supported trial | console.redhat.com; OKD as free alternative |
| RHEL 10 | No-cost Red Hat Developer Subscription for Individuals | Used for IdM, bastion, vault, git, s3, backup |
| Ubuntu Server 24.04 LTS | Free | Harbor VM |
| VMware Workstation Pro | Free | – |
| Red Hat IdM | Included in RHEL | FreeIPA upstream |
| OpenShift GitOps, Pipelines, Service Mesh, cert-manager, External Secrets, LVMS, OADP, Logging, Loki, Compliance | Included with OpenShift | Operators from the Red Hat catalogue |
| Gitea | MIT | – |
| Harbor | Apache 2.0 | CNCF graduated |
| SeaweedFS | Apache 2.0 | – |
| OpenBao | MPL 2.0 | Linux Foundation project |
| Mailpit | MIT | – |

# Appendix B · Glossary

| Term | Meaning |
|---|---|
| SNO | Single-node OpenShift: control plane and workloads on one machine |
| IdM | Red Hat Identity Management (FreeIPA): LDAP, Kerberos, DNS, CA |
| ACME | Protocol for automatic certificate issuance |
| OADP | OpenShift API for Data Protection (Velero) |
| LVMS | LVM Storage operator for local block volumes |
| UWM | User workload monitoring |
| SCC | Security Context Constraints |
| mTLS | Mutual TLS between services |
| RPO / RTO | Maximum data loss / maximum time to restore |
| ADR | Architecture decision record |
| DORA metrics | Lead time, deployment frequency, change failure rate, time to restore (DevOps) |

# Appendix C · References

- Red Hat OpenShift Container Platform 5.0 documentation and release notes: docs.redhat.com
- Installing on a single node (requirements, DNS records): OpenShift documentation
- OpenShift Logging 6 upgrade notes (Elasticsearch removed, Vector and LokiStack)
- Red Hat OpenShift Service Mesh 3 documentation
- Manage secure signatures with sigstore (`ClusterImagePolicy`, `ImagePolicy`)
- External Secrets Operator for Red Hat OpenShift
- Red Hat Developer article: automatic certificate issuing with IdM and the cert-manager operator
