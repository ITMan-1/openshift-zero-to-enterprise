# ADR-0009 · Logging 6 (Vector + LokiStack) instead of EFK

**Status:** accepted · **Date:** December 2026

## Context
Elasticsearch, Fluentd and Kibana were removed from OpenShift Logging 6.

## Decision
Use Vector, LokiStack (size 1x.demo in the lab) on the s3 VM, and the console logging UI.

## Consequences
Supported stack, lower footprint. 1x.demo is not a supported production size.
