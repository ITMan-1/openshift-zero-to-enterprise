# ADR-0010 · OADP and etcd backups to a separate vault

**Status:** accepted · **Date:** December 2026

## Context
Audit finding F2: backups never restored. Velero does not back up etcd.

## Decision
OADP (Velero + Kopia) for namespaces and volumes; cluster-backup.sh for etcd; both stored on the backup VM with no-delete credentials.

## Consequences
Namespace and cluster recovery are both possible and tested in E27.
