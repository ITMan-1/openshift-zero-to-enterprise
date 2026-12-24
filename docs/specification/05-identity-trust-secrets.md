# 9. Identity and access

![Identity and access flow](../images/identity-access.png)

## 9.1 Design

- **IdM** (`idm.orvane.internal`, realm `ORVANE.INTERNAL`) is the single source of users and groups.
- OpenShift uses an **LDAP identity provider** over **LDAPS 636**, bound with a dedicated read-only service account (`uid=svc-ocp-bind`).
- Groups are copied into OpenShift by **`oc adm groups sync`**, run as a CronJob every 30 minutes, with a whitelist so only `ocp-*`, `dev-*`, `sec-*` and `auditors` groups are imported.
- **RBAC is granted to groups only**, from Git (P1). No `RoleBinding` names a user.
- Gitea, Harbor and OpenBao also authenticate against IdM (LDAP), so one person = one account everywhere.

## 9.2 Groups and permissions

| IdM group | Cluster scope | `orvane-dev` | `orvane-staging` | `orvane-prod` | Tools |
|---|---|---|---|---|---|
| `ocp-platform-admins` | `cluster-admin` | admin | admin | admin | Argo CD admin, Harbor admin |
| `ocp-sre` | `cluster-reader`, `cluster-monitoring-view` | admin | admin | edit (break-fix) | Argo CD sync prod |
| `sec-team` | `cluster-reader`, compliance results | view | view | view | Harbor security view |
| `dev-payments` | – | edit | view | view | Argo CD sync dev |
| `dev-accounts` | – | edit | view | view | Argo CD sync dev |
| `auditors` | `cluster-reader` (no secrets) | view | view | view | Read-only everywhere |

Rules:

- `view` and `cluster-reader` do **not** include Secrets; auditors never read secret values.
- Squads have **no** write access to staging and prod. They change them only through pull requests (chapter 11).
- `edit` on prod for SRE is for incidents; every use is visible in the audit log.

## 9.3 Break-glass and kubeadmin

1. After the IdM provider works and `ocp-platform-admins` has `cluster-admin`, **delete the `kubeadmin` secret**.
2. Keep the installer's `auth/kubeconfig` (x509 client certificate) **offline** as the break-glass credential: encrypted archive on an external disk.
3. An alert fires when the `system:admin` identity is used (audit-log rule in Loki).

## 9.4 Test users

| User | Groups |
|---|---|
| `ismail` | `ocp-platform-admins` |
| `sara.sre` | `ocp-sre` |
| `omar.sec` | `sec-team` |
| `lina.dev` | `dev-payments` |
| `yassine.dev` | `dev-accounts` |
| `audit.anne` | `auditors` |

# 10. Certificates, trust and secrets

## 10.1 One internal CA

IdM includes a certificate authority (Dogtag). It is the **root of trust** for the whole lab.

| Endpoint | Certificate | Issued by | Renewal |
|---|---|---|---|
| IdM web, LDAPS | `idm.orvane.internal` | IdM CA | certmonger, automatic |
| Gitea, Harbor, OpenBao, SeaweedFS | host certificates | IdM CA (certmonger or ACME) | automatic |
| OpenShift API `api.sno` | named certificate | cert-manager → IdM ACME | automatic |
| Default ingress `*.apps.sno` | wildcard | cert-manager → IdM ACME (DNS-01) | automatic |
| Banking app | per-route / gateway | cert-manager | automatic |
| Mesh mTLS | workload certificates | Istio CA (istiod) | automatic, short-lived |

> IdM's ACME service is documented by Red Hat as a Technology Preview in RHEL 9. If ACME is not available on your IdM version, use cert-manager's **CA issuer** with an intermediate CA signed by IdM. The rest of the design does not change.

## 10.2 Distributing trust

| Who must trust the IdM CA | How |
|---|---|
| Laptop browser and CLI | Import `ca.crt` into the OS trust store |
| All RHEL/Ubuntu VMs | `ipa-client-install` or `update-ca-trust` / `update-ca-certificates` |
| OpenShift (cluster-wide) | `additionalTrustBundle` at install + `proxy/cluster` `trustedCA` ConfigMap |
| Image pulls from Harbor | `image.config.openshift.io/cluster` `additionalTrustedCA` |
| Argo CD, Tekton, External Secrets, cert-manager | Injected trusted CA bundle (`config.openshift.io/inject-trusted-cabundle`) |

## 10.3 Secrets

- **OpenBao** stores secrets in a KV v2 engine: `kv/orvane/<env>/<service>`.
- OpenShift authenticates to OpenBao with the **Kubernetes auth method**: a ServiceAccount per namespace, a policy per environment.
- The **External Secrets Operator** creates Kubernetes Secrets from `ExternalSecret` objects committed in Git. Git holds **references**, never values.
- Pipeline credentials (Harbor robot token, Gitea token, cosign key) are also in OpenBao.
- **etcd encryption** (`aesgcm`) protects Secrets at rest in the cluster.

| Secret | Path in OpenBao | Consumed by |
|---|---|---|
| PostgreSQL credentials | `kv/orvane/<env>/postgres` | accounts, payments |
| Harbor robot (push) | `kv/platform/harbor-push` | Tekton |
| Harbor robot (pull) | `kv/platform/harbor-pull` | All `orvane-*` namespaces |
| cosign private key | `kv/platform/cosign` | Tekton Chains |
| Slack webhook | `kv/platform/slack` | Alertmanager |
| S3 keys (Loki, OADP) | `kv/platform/s3-*` | Loki, OADP |

> **Lab simplification:** OpenBao runs as a single node with file storage and is unsealed by hand (Shamir keys kept offline). Production uses an HA cluster with auto-unseal.
