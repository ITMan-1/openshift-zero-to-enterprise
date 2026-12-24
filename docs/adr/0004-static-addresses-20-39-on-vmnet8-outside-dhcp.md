# ADR-0004 · Static addresses .20-.39 on VMnet8, outside DHCP

**Status:** accepted · **Date:** December 2026

## Context
VMware NAT hands out .128-.254 by DHCP; statics inside that range can collide with other labs.

## Decision
Use 192.168.163.20-.39 for KEYSTONE. Keep .128+ for DHCP and other labs.

## Consequences
No IP conflicts with the Kubernetes lab; DNS stays authoritative on IdM.
