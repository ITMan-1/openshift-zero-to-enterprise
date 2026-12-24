# ADR-0003 · Red Hat IdM as identity, DNS, CA and NTP

**Status:** accepted · **Date:** December 2026

## Context
Separate LDAP, DNS, CA and NTP VMs cost RAM and create four things to secure.

## Decision
One IdM server on RHEL 10 provides LDAP, Kerberos, DNS, a CA with ACME, and NTP.

## Consequences
One VM to protect and back up. IdM ACME is Technology Preview on RHEL 9; fallback is a cert-manager CA issuer.
