# ADR-0008 · OpenBao and External Secrets for secrets

**Status:** accepted · **Date:** December 2026

## Context
Audit finding F7: secrets in scripts and wikis. GitOps must never store secret values.

## Decision
OpenBao (Vault-compatible, MPL 2.0) on its own VM; External Secrets Operator for Red Hat OpenShift syncs values into Kubernetes Secrets.

## Consequences
Git holds references only. OpenBao must be unsealed after a restart in the lab.
