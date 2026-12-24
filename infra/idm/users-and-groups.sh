#!/bin/bash
# KEYSTONE users and groups in IdM (episode E03). Requires: kinit admin
# Passwords are set interactively (--password prompts); nothing secret is stored here.
set -euo pipefail
for g in ocp-platform-admins ocp-sre sec-team dev-payments dev-accounts auditors; do
  ipa group-add "$g" --desc="KEYSTONE $g" 2>/dev/null || echo "exists: $g"
done
user() { ipa user-add "$1" --first="$2" --last="$3" --password 2>/dev/null || echo "exists: $1"; ipa group-add-member "$4" --users="$1" >/dev/null; }
user ismail      Ismail AitZaid ocp-platform-admins
user sara.sre    Sara   SRE     ocp-sre
user omar.sec    Omar   Security sec-team
user lina.dev    Lina   Payments dev-payments
user yassine.dev Yassine Accounts dev-accounts
user audit.anne  Anne   Auditor auditors
# Read-only bind account for OpenShift OAuth and group sync
ipa user-add svc-ocp-bind --first=Service --last=OpenShift --password 2>/dev/null || true
