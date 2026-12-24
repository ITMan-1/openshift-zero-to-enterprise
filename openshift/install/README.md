# OpenShift install (episodes E09–E10)

```bash
mkdir -p ~/sno && cp install-config.yaml.template ~/sno/install-config.yaml
cp agent-config.yaml.template ~/sno/agent-config.yaml
# fill pull secret, SSH key, IdM CA and the VM MAC address, then:
openshift-install agent create image --dir ~/sno          # -> ~/sno/agent.x86_64.iso
# boot the sno VM from the ISO, then:
openshift-install agent wait-for bootstrap-complete --dir ~/sno
openshift-install agent wait-for install-complete  --dir ~/sno
```

Before installing, check etcd disk latency on a test VM with the same disk (99th percentile fdatasync < 10 ms):

```bash
fio --rw=write --ioengine=sync --fdatasync=1 --directory=/var/lib/etcd-test --size=22m --bs=2300 --name=etcd
```

Keep the cluster running for 24 hours after install so the first certificate rotation completes.
Never commit `~/sno` (it contains the pull secret and the kubeconfig).
