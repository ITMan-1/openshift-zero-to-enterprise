#!/bin/bash
# Create the KEYSTONE DNS records in IdM (run on idm after ipa-server-install with --setup-dns).
# Episode E02. Requires: kinit admin
set -euo pipefail
ZONE=orvane.internal
ipa dnszone-show 163.168.192.in-addr.arpa. >/dev/null 2>&1 || ipa dnszone-add 163.168.192.in-addr.arpa.

add() { ipa dnsrecord-add "$ZONE" "$1" --a-rec="$2" --a-create-reverse 2>/dev/null || echo "exists: $1"; }

add bastion       192.168.163.20
add vault         192.168.163.22
add git           192.168.163.23
add registry      192.168.163.24
add s3            192.168.163.25
add backup        192.168.163.26
add master-0.sno  192.168.163.30

# OpenShift single node: api, api-int and the apps wildcard all point to the node
ipa dnsrecord-add "$ZONE" api.sno      --a-rec=192.168.163.30 2>/dev/null || true
ipa dnsrecord-add "$ZONE" api-int.sno  --a-rec=192.168.163.30 2>/dev/null || true
ipa dnsrecord-add "$ZONE" '*.apps.sno' --a-rec=192.168.163.30 2>/dev/null || true

# Checks (AT-01)
for n in api.sno api-int.sno test.apps.sno master-0.sno registry; do
  printf '%-22s %s\n' "$n" "$(dig +short "$n.$ZONE" @127.0.0.1)"
done
dig +short -x 192.168.163.30 @127.0.0.1
