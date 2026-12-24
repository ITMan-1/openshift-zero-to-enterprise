# 13. Security controls

Each control maps to an audit finding and leaves **evidence** an auditor can check.

| Finding | Control | Implementation | Evidence |
|---|---|---|---|
| F1 Access | Named identities | IdM LDAPS identity provider, `kubeadmin` removed | `oc get oauth cluster -o yaml`, absence of `kubeadmin` secret |
| F1 | Least privilege | Group-based RBAC from Git | `banking-config` and `keystone-platform` history, `oc auth can-i --list` |
| F1 | Traceability | API audit logs to Loki (30 days) | Loki query `{log_type="audit"}` |
| F2 Backups | Restorable backups | OADP schedules, etcd backup, separate vault | Restore drill report (AT-13, AT-14) |
| F3 Change | Reviewed changes | Protected branches, 2 approvers for prod, Argo CD | Pull requests, Argo CD history |
| F4 Software | Trusted images | Harbor scanning + CVE policy, Tekton Chains signing, `ImagePolicy` | Harbor scan report, signature, rejected pod event |
| F5 Network | Segmentation | Default-deny NetworkPolicy, mesh mTLS STRICT + AuthorizationPolicy | Blocked connection test (AT-10, AT-11), Kiali graph |
| F5 | Workload hardening | SCC `restricted-v2`, no privileged pods in apps | `oc get pods -o yaml` securityContext |
| F6 Detection | Monitoring | UWM, PrometheusRules, Alertmanager routing | Alert in Slack + Mailpit (AT-12) |
| F7 Secrets | Secrets manager | OpenBao + External Secrets, no secret in Git | Repo scan with `gitleaks` in CI, `ExternalSecret` status |
| – | Data at rest | etcd encryption `aesgcm` | `oc get apiserver cluster -o yaml` |
| – | Benchmark | Compliance Operator, CIS profile, weekly | `ComplianceCheckResult` list |
| – | Host baseline | RHEL VMs: firewalld, SELinux enforcing, IdM-managed SSH and sudo | `getenforce`, IdM HBAC rules |

**Optional (if the laptop allows ~8 GB more):** Red Hat Advanced Cluster Security for runtime detection, network graph and policy-as-code. It is described in one bonus episode.

# 14. Observability

![Observability and protection](../images/observe-protect.png)

## 14.1 Metrics and alerts

- **Platform monitoring** (built in) watches the cluster.
- **User workload monitoring** is enabled; each service has a `ServiceMonitor`.
- **Alert routing** (Alertmanager):

| Severity | Examples | Route |
|---|---|---|
| `critical` | Banking API SLO burn rate high, pod crash-looping in `orvane-prod`, etcd backup missing > 26 h, break-glass used | Slack `#orvane-oncall` + e-mail (Mailpit) |
| `warning` | Disk > 80 %, certificate expiring < 14 days, PVC almost full | Slack `#orvane-platform` |
| `info` | Deployments, sync events | Not paged |

- **SLOs** for the banking API: availability **99.5 %** over 30 days; p95 latency **< 300 ms**. Burn-rate alerts on 1 h and 6 h windows.

## 14.2 Logs

- **Vector** collects application, infrastructure and **audit** logs (`ClusterLogForwarder`, `observability.openshift.io/v1`).
- **LokiStack** stores them in the `loki` bucket on the S3 VM. Size `1x.demo` (lab only; production uses a supported size).
- Logs are viewed in the OpenShift console (logging UI plugin of the Cluster Observability Operator). Squads see only their namespaces.
- Retention: application 7 days, infrastructure 7 days, audit **30 days**.

> The old EFK stack (Elasticsearch, Fluentd, Kibana) was removed in OpenShift Logging 6. KEYSTONE uses the current supported stack.

## 14.3 Dashboards

| Dashboard | Where | Audience |
|---|---|---|
| Cluster health | OpenShift console | Platform, SRE |
| Banking golden signals (rate, errors, duration, saturation) | Console dashboards (ConfigMap) or Grafana Operator | SRE, squads |
| Mesh topology and mTLS | Kiali | SRE, security |
| Pipeline runs | OpenShift Pipelines console | Squads |
| Vulnerabilities | Harbor | Security |

# 15. Backup and disaster recovery

## 15.1 What is protected

| Asset | Tool | Schedule | Destination | Retention | RPO |
|---|---|---|---|---|---|
| `orvane-prod` (resources + volumes) | OADP (Velero + Kopia data mover, CSI snapshots) | **hourly** | `backup` VM, bucket `velero` | 48 h hourly, 14 days daily | 1 h |
| `orvane-dev`, `orvane-staging` | OADP | daily | `backup` VM | 7 days | 24 h |
| etcd | `cluster-backup.sh` (CronJob on the node) | daily 02:00 | node → bastion → `backup` VM, bucket `etcd` | 14 days | 24 h |
| Platform configuration | Git (Gitea) | every change | `git` VM + mirror to GitHub (public parts) | forever | 0 |
| Gitea, Harbor, IdM data | VM-level backup scripts | daily | `backup` VM | 7 days | 24 h |
| Offline copy | manual export | weekly (lab) | laptop external disk | 4 copies | 7 days |

## 15.2 Protection of the backups

- The `backup` VM is **only** reachable by the node and the bastion (firewalld).
- The OADP credential can **write and read but not delete** objects; lifecycle rules on the vault expire old backups.
- Backup keys are in OpenBao; the S3 admin key is offline.

## 15.3 Recovery objectives and drills

| Scenario | Procedure | RTO target | Drill episode |
|---|---|---|---|
| Bad release | Revert the pull request; Argo CD syncs the previous digest | 10 min | S3 |
| Deleted namespace `orvane-prod` | OADP restore from the last hourly backup | **< 2 h** (lab: ~15 min) | S5 |
| Corrupted PVC (database) | OADP restore of the PVC + app restart | < 2 h | S5 |
| Lost etcd / broken control plane | Restore etcd from the daily snapshot (`cluster-restore.sh`) | < 4 h | S5 |
| Lost node / laptop | Reinstall from Git (agent ISO), restore OADP backups | < 1 day | S5 (finale) |

> **Velero is not a cluster backup.** OADP restores namespaces and volumes; only the **etcd backup** restores the cluster's own state. Both are needed.
