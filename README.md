# Salesforce Bento

Les visiteurs d'un site Salesforce créent une case ; elle arrive ici sous forme de **Pull Request**, puis elle est contrôlée, fusionnée et déployée automatiquement avec **sfdx-hardis**.

| Répertoire | Rôle |
|---|---|
| `bento/` | Le mur bento : type de métadonnées `BentoCase__mdt`, contrôleur Apex, composant `bentoWall`, droits |
| `cases/` | Une case = un fichier = un composant déployable |
| `scripts/guard.py` | Contrôle d'une case avant tout déploiement |

## Pipeline

| Événement | Workflow | Étapes |
|---|---|---|
| Pull Request `case/*` | `check-bento.yml` | `Guard` (un seul fichier ajouté, valeurs autorisées) → `Check` (`deploy:smart --check`) → `Merge` → `Deploy` |
| Autre Pull Request | `check-deploy.yml` | `deploy:smart --check`, sans fusion automatique |
| Push sur `main` | `process-deploy.yml` | `deploy:smart` |

## Masquer une case

Dans son fichier, passer `IsHidden__c` à `true` puis pousser sur `main`. Une modification faite dans Setup serait écrasée au déploiement suivant. Le texte reste dans l'historique Git.

## Mise en place

1. Secret GitHub `SFDX_AUTH_URL_MAIN` : URL d'authentification de l'org cible.
2. *Settings* → *Actions* → *General* → *Workflow permissions* : lecture et écriture.

Emojis : [OpenMoji](https://openmoji.org), licence [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
