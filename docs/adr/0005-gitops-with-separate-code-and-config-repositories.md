# ADR-0005 · GitOps with separate code and config repositories

**Status:** accepted · **Date:** December 2026

## Context
Pipelines must update dev automatically but never staging or prod.

## Decision
banking-app holds code; banking-config holds Kustomize overlays per environment. Pipelines commit only to envs/dev. Prod sync is manual.

## Consequences
Clear audit trail; rollback is a revert. Two repos to maintain.
