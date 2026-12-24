# ADR-0007 · SeaweedFS for S3-compatible object storage

**Status:** accepted · **Date:** December 2026

## Context
Loki and OADP need S3. MinIO community edition went source-only in October 2025 and into maintenance mode in December 2025.

## Decision
Use SeaweedFS (Apache 2.0, maintained) for the s3 and backup VMs. Garage and Ceph RGW are documented alternatives.

## Consequences
An actively maintained S3 server with published binaries. Production would use ODF, Ceph RGW or an enterprise S3 with object lock.
