# Travailler dans Pantavisor k0s

- Producteur indépendant d'un conteneur système, pas une distribution du noyau
  ni une image de pod. `build/component.json` distingue version de l'intégration
  et binaire k0s amont. Le profil de build producteur s'appelle **base** (export
  `dist/base/`), le profil System consommateur s'appelle **k0s**.
- Lire `runtime/contract.json`, `runtime/lxc.conf.in`, `services/k0s-init`,
  `services/k0s-ready` et `docs/integration.md`. Conserver la séparation entre
  privilèges Linux nécessaires aux pods et rôle Pantavisor `nobody`.
- Ne pas monter un second socket `pv-ctrl` ou donner `mgmt` pour réparer un
  signal READY. Ce signal dépend de l'API **et** du nœud local ; prendre en compte
  la capacité du BSP `kubernetes-readiness-v1`. Pas de PKI avant `time-ready`.
- System valide et monte le NVMe ; ce dépôt ne le formate ni ne code sa série,
  son UUID ou son chemin. Préserver `/var/lib/k0s`, les workloads et le marqueur
  de stockage lors des upgrades ; la réversibilité d'un changement Kubernetes
  ne découle pas de celle du rootfs.
- Garder scripts, recette Yocto, dépendances, config et métadonnées cohérents.
  Vérifier `task check`, build/package frais, `python3 build/smoke.py dist/base` ;
  un changement de runtime doit aussi passer le test System API/nœud, DNS,
  Service inter-pods et PVC après reboot. Ne publier aucun kubeconfig/PKI.
- `main`, commits locaux avec raison, pas de push automatique. Préserver le
  workflow consommateur généré par le catalogue et les tags `v<VERSION>`.
