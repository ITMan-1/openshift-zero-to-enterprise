# Acceptance tests

Each test proves one or more requirements of the specification (chapter 17). Scripts are added in the episode shown.

| ID | Test | Episode |
|---|---|---|
| AT-01 | Foundations: DNS, NTP, certificates, rebuild from the repository | E02, E03, E10, E12 |
| AT-02 | IdM login and group-based RBAC | E11 |
| AT-03 | No shared admin; break-glass alert | E11, E25 |
| AT-04 | Commit to running in dev in < 15 min | E18, E21 |
| AT-05 | Critical CVE blocked by pipeline and Harbor | E19 |
| AT-06 | Unsigned image refused | E19 |
| AT-07 | Drift reverted by Argo CD | E15 |
| AT-08 | Prod change needs 2 approvals and a manual sync | E20 |
| AT-09 | No secret in Git; OpenBao rotation reaches the pod | E17 |
| AT-10 | Default deny, quotas, privileged pod rejected | E16 |
| AT-11 | mTLS STRICT and AuthorizationPolicy | E22, E23 |
| AT-12 | Alert in Slack and Mailpit in < 5 min; logs and audit searchable | E24, E25 |
| AT-13 | Delete and restore orvane-prod within RTO/RPO | E27 |
| AT-14 | etcd backup off-node and restore drill | E26, E27 |
| AT-15 | etcd encryption and compliance scan evidence | E14 |
| AT-16 | Upgrade and laptop restart | E28 |
