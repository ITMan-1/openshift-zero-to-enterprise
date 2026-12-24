# Episodes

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


## Conventions for every episode

- Folder `docs/episodes/EXX-short-name/` with `README.md`: goal, start state, steps, commands, acceptance test, what's next.
- Git tag `epXX-done` at the end of the episode.
- Versions used on screen are written at the top of the episode README.
- No secret, token or pull secret is ever committed; screen recordings blur them.
