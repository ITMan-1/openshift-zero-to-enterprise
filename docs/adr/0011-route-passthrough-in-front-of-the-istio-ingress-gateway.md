# ADR-0011 · Route passthrough in front of the Istio ingress gateway

**Status:** accepted · **Date:** December 2026

## Context
The mesh must terminate TLS and enforce policies, while OpenShift keeps one entry point on *.apps.

## Decision
A passthrough Route sends bank.apps.sno traffic to the Istio ingress gateway, which holds the cert-manager certificate.

## Consequences
One ingress path, end-to-end TLS, mesh policies apply from the edge.
