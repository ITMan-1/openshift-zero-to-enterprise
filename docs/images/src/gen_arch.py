#!/usr/bin/env python3
"""Generate the KEYSTONE target-architecture diagram (HTML + SVG connectors)."""
W, H = 1800, 1460
els, paths, flows = [], [], []

def card(x, y, w, h, title, ip='', os='', tags=(), cls='', body=''):
    t = ''.join(f'<span class="tag {c}">{s}</span>' for s, c in tags)
    ipx = f'<span class="ip">{ip}</span>' if ip else ''
    osx = f'<div class="os">{os}</div>' if os else ''
    bx = f'<p>{body}</p>' if body else ''
    els.append(f'<div class="card {cls}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><h4>{title}{ipx}</h4>{osx}{bx}<div>{t}</div></div>')

def op(x, y, w, h, title, body, n='', cls=''):
    b = f'<span class="bd {"k" if n=="0" else ""}" style="height:18px;min-width:18px;font-size:10px;box-shadow:none">{n}</span>' if n else ''
    els.append(f'<div class="op {cls}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><h5>{title}{b}</h5><p>{body}</p></div>')

def flow(pts, n, label, lx=None, ly=None, red=False, dash=False, anchor='mid'):
    d = 'M' + ' L'.join(f'{a},{b}' for a, b in pts)
    col = '#ee0000' if red else '#151515'
    da = ' stroke-dasharray="6 5"' if dash else ''
    paths.append(f'<path d="{d}" stroke="{col}" stroke-width="2.2" fill="none"{da} marker-end="url(#{"ar" if red else "a"})"/>')
    if lx is None:
        (x1, y1), (x2, y2) = pts[0], pts[-1]
        lx, ly = (x1 + x2) / 2, (y1 + y2) / 2
    k = ' k' if n == '0' else ''
    lab = f'<span class="lb">{label}</span>' if label else ''
    flows.append(f'<div class="fl" style="left:{lx}px;top:{ly}px;transform:translate(-50%,-50%)"><span class="bd{k}">{n}</span>{lab}</div>')

# ---------- zones
els.append('<div class="zone" style="left:40px;top:300px;width:1720px;height:900px"></div>')
els.append('<span class="zl" style="left:300px;top:288px">Lab network · VMnet8 NAT · 192.168.163.0/24</span>')

# ---------- people (top)
card(60, 160, 360, 104, 'Platform &amp; SRE', os='IdM groups ocp-platform-admins · ocp-sre', body='Administer from the bastion: oc, Ansible, Argo CD.')
card(440, 160, 280, 104, 'Security &amp; auditors', os='sec-team · auditors', body='Read-only views, scans and audit logs (login flow 10).')
card(750, 160, 300, 104, 'Customers', os='bank.apps.sno.orvane.internal', body='Online banking in the browser, HTTPS 443.', cls='r')
card(1380, 160, 360, 104, 'Squads (developers)', os='dev-payments · dev-accounts', body='Push code and open pull requests in Gitea.')

# ---------- left column VMs
L = 60; LW = 360
card(L, 390, LW, 120, 'bastion', '.20', 'RHEL 10 · admin entry', [('oc · installer', ''), ('Ansible', ''), ('Mailpit', ''), ('etcd backup relay', '')])
card(L, 540, LW, 190, 'idm', '.21', 'RHEL 10 · Red Hat IdM', [('LDAP · Kerberos', 'k'), ('DNS', 'k'), ('CA + ACME', 'k'), ('NTP', 'k'), ('HBAC · sudo rules', '')], 'k',
     'Authoritative DNS: api · api-int · *.apps.sno → .30')
card(L, 755, LW, 100, 'vault', '.22', 'RHEL 10 · OpenBao', [('KV v2', ''), ('Kubernetes auth', '')])
card(L, 870, LW, 100, 's3', '.25', 'RHEL 10 · SeaweedFS S3', [('bucket loki', ''), ('artifacts', '')])
card(L, 1030, LW, 104, 'Laptop host', '.1', 'Windows / Linux · VMware Workstation Pro', [('64 GB RAM', ''), ('1 TB NVMe', ''), ('browser · oc', '')])

# ---------- right column VMs
R = 1380; RW = 360
card(R, 390, RW, 230, 'git', '.23', 'RHEL 10 · Gitea', [('banking-app', ''), ('banking-config', ''), ('keystone-platform', ''), ('protected branches', 'r')], '',
     'Code and config in separate repositories; prod changes need 2 approvals.')
card(R, 650, RW, 130, 'registry', '.24', 'Ubuntu 24.04 · Harbor', [('Trivy CVE policy', 'r'), ('robot accounts', ''), ('cosign signatures', '')])
card(R, 800, RW, 105, 'backup', '.26', 'RHEL 10 · SeaweedFS vault', [('bucket velero', 'k'), ('bucket etcd', 'k'), ('write, no delete', '')], 'k')
card(R, 920, RW, 105, 'Notifications', '', 'Slack (Internet) · Mailpit on bastion', [('#orvane-oncall', ''), ('e-mail', '')])

# ---------- OpenShift box
OX, OY, OW, OH = 600, 340, 600, 815
els.append(f'<div class="card r" style="left:{OX}px;top:{OY}px;width:{OW}px;height:{OH}px;border-width:2.5px;border-radius:22px;box-shadow:0 34px 60px -44px rgba(238,0,0,.7)"></div>')
els.append(f'<div style="position:absolute;left:{OX+22}px;top:{OY+18}px;width:250px"><div style="font:700 19px/1.1 RHD">OpenShift 5</div><div style="font:500 11.5px/1.4 RHM;color:#78716c;margin-top:4px">single node · master-0.sno · .30</div></div>')
els.append(f'<div style="position:absolute;left:{OX+330}px;top:{OY+16}px;width:250px;text-align:right"><span class="tag r">api.sno :6443</span><span class="tag r">*.apps.sno :443</span><span class="tag">RHCOS 10 · 12 vCPU · 36 GB</span></div>')
cx = [OX + 22, OX + 214, OX + 406]; cw = 172
rows = [420, 530, 640, 750, 860]; rh = 80
G = [
  [('Control plane', 'API server · etcd (AES-GCM) · scheduler', '0 · 14'), ('Router', 'HAProxy · *.apps · IdM certificates', '9'), ('OpenShift GitOps', 'Argo CD · app of apps · sync waves', '6')],
  [('OAuth', 'LDAP identity provider · group sync', '10'), ('Istio ingress gateway', 'TLS ends here · Gateway + VirtualService', '9'), ('Pipelines', 'OpenShift Pipelines · Tekton · Chains · Trivy', '2–5')],
  [('cert-manager', 'ACME issuer → IdM CA', '16'), ('Service Mesh 3', 'istiod · mTLS STRICT · Kiali', ''), ('Image policy', 'sigstore ImagePolicy · CRI-O verify', '7')],
  [('External Secrets', 'ClusterSecretStore → OpenBao', '15'), ('LVM Storage', 'block PVs · CSI snapshots', ''), ('OADP', 'Velero + Kopia · schedules', '13')],
  [('Logging 6', 'Vector → LokiStack · audit logs', '12'), ('Compliance Operator', 'CIS profile · weekly scan', ''), ('Monitoring', 'platform + user workloads · Alertmanager', '11')],
]
for r, row in enumerate(G):
    for c, (t, b, n) in enumerate(row):
        op(cx[c], rows[r], cw, rh, t, b, n, 'r' if t in ('OpenShift GitOps', 'Pipelines', 'Service Mesh 3') else '')
# tenants band
TY = 985
els.append(f'<span class="sec" style="left:{OX+22}px;top:{TY-16}px">Tenants · deny-by-default namespaces</span>')
op(cx[0], TY, cw, 92, 'orvane-dev', 'auto-sync · squads edit · CVE gate + signature required')
op(cx[1], TY, cw, 92, 'orvane-staging', 'promotion by PR · 1 approval · canary 90/10')
op(cx[2], TY, cw, 92, 'orvane-prod', 'PR + 2 approvals · manual sync · hourly backup', cls='r')
els.append(f'<div style="position:absolute;left:{OX+22}px;top:{TY+108}px;width:556px;display:flex;gap:6px;align-items:center;flex-wrap:wrap">'
           '<span class="tag k">gateway</span><b style="color:#ee0000">→</b><span class="tag k">web-portal</span><b style="color:#ee0000">→</b>'
           '<span class="tag k">accounts</span><span class="tag k">payments</span><b style="color:#ee0000">→</b><span class="tag k">notifications</span><span class="tag k">postgres</span>'
           '<span class="tag">+ orvane-cicd (pipelines)</span></div>')

# ---------- connectors (x of edges)
Le = L + LW; Oe = OX; Or = OX + OW; Ri = R
# people
paths.append('<path d="M130,264 L130,390" stroke="#a8a29e" stroke-width="2" fill="none" stroke-dasharray="5 4" marker-end="url(#a)"/>')
flow([(900, 264), (900, 420)], '9', 'HTTPS 443', 900, 318, red=True)
flow([(1560, 264), (1560, 390)], '1', 'push code · 8 pull request', 1560, 326)
# left
flow([(Le, 445), (Oe + 22, 445)], '0', 'install · oc 6443', 510, 445)
flow([(Oe + 22, 485), (Le, 485)], '14', 'etcd backup', 510, 485)
flow([(Oe + 22, 570), (Le, 570)], '10', 'LDAPS 636', 510, 570)
flow([(Oe + 22, 680), (Le, 680)], '16', 'ACME 443', 510, 680)
flow([(Oe + 22, 790), (Le, 790)], '15', 'secrets 8200', 510, 790)
flow([(Oe + 22, 900), (Le, 900)], '12', 'logs → S3', 510, 900)
# right
flow([(Ri, 460), (Or - 22, 460)], '6', 'sync config', 1290, 460)
flow([(Ri, 548), (Or - 22, 548)], '2', 'webhook', 1290, 548)
flow([(Or - 22, 578), (Ri, 578)], '5', 'update digest', 1290, 578)
flow([(Or - 22, 604), (1300, 604), (1300, 672), (Ri, 672)], '4', 'push + sign', 1300, 638)
flow([(Ri, 702), (Or - 22, 702)], '7', 'pull + verify', 1290, 702)
flow([(Or - 22, 818), (Ri, 818)], '13', 'backups → S3', 1290, 818)
flow([(Or - 22, 932), (Ri, 932)], '11', 'alerts', 1290, 932)

# ---------- legend
LEG = [
 ('0', 'Install from the bastion (agent ISO); admins use oc'), ('1', 'Squad pushes code to Gitea'), ('2', 'Webhook starts the Tekton pipeline'),
 ('3', 'Pipeline tests, builds and scans (Trivy gate)'), ('4', 'Image pushed to Harbor and signed (Chains)'), ('5', 'Pipeline writes the new digest to envs/dev'),
 ('6', 'Argo CD syncs the platform and apps from Git'), ('7', 'Node pulls the image and verifies the signature'), ('8', 'Promotion to staging and prod by pull request'),
 ('9', 'Customers → Router → Istio gateway → services'), ('10', 'Login: OAuth → IdM over LDAPS'), ('11', 'Alerts → Slack and Mailpit'),
 ('12', 'Logs: Vector → LokiStack → s3'), ('13', 'OADP backups → backup vault'), ('14', 'etcd backup → bastion → vault'),
 ('15', 'External Secrets reads OpenBao'), ('16', 'cert-manager gets certificates from IdM ACME'), ('', ''),
]
leg = ''.join(f'<div><span class="bd{" k" if n=="0" else ""}">{n}</span>{t}</div>' if n else '<div></div>' for n, t in LEG)
els.append(f'<div class="leg" style="left:60px;top:1228px;width:1680px;grid-template-columns:repeat(3,1fr)">{leg}</div>')

head = ('<div class="ttl"><div class="eb">Project KEYSTONE · Orvane Bank · target architecture</div>'
        '<div class="h">OpenShift 5 platform for a regulated bank, on one laptop</div>'
        '<div class="sub">Each numbered arrow is one flow, described in the legend and in chapter 7.3. '
        'The number on a component inside OpenShift shows which service handles it. Gateway and VMware DNS .2 · domain orvane.internal.</div></div>')
svg = (f'<svg style="position:absolute;left:0;top:0" width="{W}" height="{H}"><defs>'
       '<marker id="a" markerUnits="userSpaceOnUse" markerWidth="12" markerHeight="12" refX="10" refY="6" orient="auto"><path d="M0,1 L11,6 L0,11 z" fill="#151515"/></marker>'
       '<marker id="ar" markerUnits="userSpaceOnUse" markerWidth="12" markerHeight="12" refX="10" refY="6" orient="auto"><path d="M0,1 L11,6 L0,11 z" fill="#ee0000"/></marker>'
       '</defs>' + ''.join(paths) + '</svg>')
html = (f'<!DOCTYPE html><html><head><meta charset="utf-8"><link rel="stylesheet" href="ds.css"></head><body>'
        f'<div class="cv" style="width:{W}px;height:{H}px">{head}{"".join(els)}{svg}{"".join(flows)}'
        f'<div class="foot" style="left:60px;top:{H-30}px">github.com/ITMan-1/openshift-zero-to-enterprise · Ismail AIT ZAID · RHCA</div></div></body></html>')
open('target-architecture.html', 'w').write(html)
