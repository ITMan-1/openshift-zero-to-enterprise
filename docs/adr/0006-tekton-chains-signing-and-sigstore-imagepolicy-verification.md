# ADR-0006 · Tekton Chains signing and sigstore ImagePolicy verification

**Status:** accepted · **Date:** December 2026

## Context
Audit finding F4: software of unknown origin runs in production.

## Decision
Tekton Chains signs every image with a cosign key stored in OpenBao. An ImagePolicy in orvane-* namespaces accepts only that key.

## Consequences
Unsigned images cannot run. Key rotation must be planned.
