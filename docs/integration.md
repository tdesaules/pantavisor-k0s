# Ajouter k0s à une base Pantavisor existante

L'export public de ce dépôt est le **serveur** Kubernetes, pas Core et pas un
installateur. Les clients résident dans Core ; la politique disques, ressources
et mise à jour appartient à System.

1. Construire depuis ce checkout : `task check && task build && task package`,
   `python3 build/smoke.py dist/base`. Ou récupérer, depuis System,
   `fetch-component --reference ghcr.io/tdesaules/pantavisor-k0s/component@sha256:…
   --output dist/k0s`. Donner à System le répertoire d'export vérifié (`dist/base`
   côté producteur), pas un `docker save`.
2. Identifier la base v2, la génération active, la révision et son rendu privé.
   Vérifier que le BSP satisfait `requires`, dont `kubernetes-readiness-v1`,
   l'heure, les modules et cgroups v2. Le template exige quatre montages
   persistants et un budget mémoire qui laisse la réserve hôte, la réserve
   kubelet et la marge d'éviction ; ne pas appeler `k0s install` depuis Core.
3. Renseigner les identités du **NVMe ext4** de cette carte. Dans le secours
   l'opérateur vérifie la partition et prépare le layout avec System
   `app-storage-init` (plan puis `--apply`). Le runtime n'accepte que le marqueur
   `.ventuno-app-storage` et les identités attendues ; aucun formatage automatique.
4. Depuis System, assembler `--profile k0s` avec le même Core, choisir le
   contrat générationnel. Exécuter `add-k0s` puis `generation-update` comme
   dans [le pas-à-pas](https://github.com/tdesaules/pantavisor-system/blob/main/docs/postinstall.md).
   Le premier prépare un état et un delta, le second les dépose. Le redémarrage
   reste séparé. Conserver l'état précédent et l'export k0s exact.

## Contrôle après boot

```sh
# Dans Core
cat /proc/cmdline /run/platform/time-ready /trial-status/health.status
pvcontrol containers ls
cat /k0s-access/status /k0s-access/resources.status
export KUBECONFIG=/k0s-access/admin.conf
kubectl get --raw=/readyz
kubectl get node -o custom-columns=NAME:.metadata.name,UID:.metadata.uid
kubectl get pods,svc,pvc -A -o wide
```

Attendre Core et k0s `READY`, `applications_ready=1` et un nœud `Ready`.
Créer un témoin unique sur un PVC de test, le lire depuis un pod client via
le nom DNS du Service. Après reboot : même UID, même valeur, Core et son `/data`
toujours accessibles. Un fichier présent sur disque ou un simple `/readyz` ne
prouve pas que le réseau et les contrôleurs Kubernetes fonctionnent.

Si l'application tarde : vérifier `/clock-status/time-ready` **dans k0s**,
`/run/platform/time-ready` **dans Core**, les identités ext4, les parents de
configuration traversables (`/etc`), le journal `/k0s-access/service.log` et
les EndpointSlices. Ne pas régénérer la PKI pour contourner un mauvais montage.

## Remplacement ultérieur

Pour le même contrat et le même template, `component-revision --installed-state
… --previous-component … --component … --revision locals/k0s-next --output …`
remplace le rootfs dans un nouvel état. `revision-stage` le dépose ; `pvcontrol
cmd run locals/k0s-next` l'essaie. Vérifier la révision, le réseau, le nœud et
le PVC, puis retenir l'état candidat comme référence. En cas d'échec de readiness,
observer le rejet `ERROR` et l'ancienne révision avant toute intervention.
Sauvegarder et vérifier la compatibilité des données du cluster avant un changement
de version amont ; le rollback du BSP ou du SquashFS ne restaure pas l'etcd/PKI.
