# Contrat `pantavisor-k0s-v1`

Le descripteur est [`runtime/contract.json`](../runtime/contract.json) ; le template
[`runtime/lxc.conf.in`](../runtime/lxc.conf.in) définit le conteneur sans adresses
physiques de disque ni valeurs de RAM propres à une carte.

## Prérequis fournis par System

- Linux ARM64 et les fonctionnalités Kubernetes/containerd nécessaires.
- Réseau hôte, cgroups v2 délégués, limite mémoire numérique et propagation des
  montages compatible avec les pods.
- Modules réseau/netfilter, OverlayFS et configuration du noyau accessibles.
- Volumes persistants sur `/var/lib/k0s`, `/data`, `/var/log` et `/access`.
  Le contrat initial exige ext4 ; d'autres formats restent à qualifier.
- Heure fiable et marqueur `/clock-status/time-ready` avant la création de PKI.

Les cgroups, capacités et accès aux périphériques en font un conteneur système
privilégié. Le rôle Pantavisor `nobody` ne signifie pas que k0s est un processus
Linux non privilégié. L'image OCI doit être exécutée avec ce contrat.

## Configuration du service

Le fichier `/etc/pantavisor/k0s.env` est injecté au déploiement. Voir
[`config/k0s.env.example`](../config/k0s.env.example).

- `K0S_NODE_NAME`, `K0S_CLUSTER_NAME` : identités configurables.
- `K0S_NODE_ADDRESS` : adresse explicite, ou adresse de la route IPv4 par défaut.
- `K0S_DNS_SERVERS` : résolveurs explicites ; aucun cas particulier QEMU.
- `K0S_POD_CIDR`, `K0S_SERVICE_CIDR`, `K0S_MAX_PODS` : réseau et capacité.
- `K0S_HOST_RESERVE_MIB`, `K0S_KUBE_RESERVE_MIB`, `K0S_EVICTION_MIB` : réserves
  traduites en configuration kubelet à partir du plafond cgroup fourni.
- `K0S_DISABLED_COMPONENTS` : liste séparée par des virgules.

System choisit les budgets et les montages. Le service k0s possède la génération
de `k0s.yaml`, du worker profile et le lancement de containerd/kubelet via k0s.

## Observabilité et arrêt

Le service publie son état et ses logs dans `/access`. Son kubeconfig est copié
atomiquement dans `/access/admin.conf` avec permissions 0600. L'hôte peut exposer
ce répertoire en lecture seule au Core de gestion.

Un échec du service reste inspectable. Le contrat `readinessSignal` annonce une
readiness de démarrage native optionnelle : le consommateur fournit le socket
Pantavisor et `K0S_PANTAVISOR_READY=1`, puis exige l'objectif `READY` avec un délai
de 900 secondes. Le service n'envoie le signal qu'après réussite de `/readyz` et
du contrôle `Ready` du nœud local ; l'échec d'envoi empêche la confirmation.

Le socket est utilisé uniquement pour `POST /signal`, qui identifie le conteneur
appelant et n'exige pas le rôle `mgmt`. Le consommateur doit conserver les rôles
non privilégiés du composant. Sans activation explicite, le comportement hérité
reste `STARTED` et ne garantit pas une API Kubernetes saine.

Ce signal valide le démarrage, pas la disponibilité permanente ni la compatibilité
des données lors d'un downgrade. La qualification QEMU et matérielle de cette
nouvelle intégration doit précéder sa promotion en release.
Le nouveau composant requiert la capacité BSP `kubernetes-readiness-v1` pour que
les appels provenant de sous-cgroups soient correctement attribués et que le
watchdog de gestion n'interrompe pas le délai applicatif. Les BSP publiés avant
cette capacité ne satisfont pas ce contrat.
SIGTERM arrête le processus enfant et synchronise les données.
