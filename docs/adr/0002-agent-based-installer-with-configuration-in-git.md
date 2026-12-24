# ADR-0002 · Agent-based Installer with configuration in Git

**Status:** accepted · **Date:** December 2026

## Context
The install must be repeatable on camera and by viewers, without a web wizard state.

## Decision
Use openshift-install agent create image with install-config.yaml and agent-config.yaml templates stored in openshift/install. Assisted Installer is the fallback.

## Consequences
The cluster can be rebuilt from Git in under an hour. Secrets (pull secret) stay out of Git.
