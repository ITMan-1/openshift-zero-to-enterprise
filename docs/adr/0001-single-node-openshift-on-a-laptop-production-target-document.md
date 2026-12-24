# ADR-0001 · Single-node OpenShift on a laptop, production target documented

**Status:** accepted · **Date:** December 2026

## Context
The series must run on one 64 GB laptop. A 3-node cluster needs ~3× the RAM.

## Decision
Install SNO (12 vCPU, 36 GB). Document every lab-only simplification and its production equivalent (spec 7.5).

## Consequences
No HA, short outage on upgrades. The design stays credible because the gap is explicit.
