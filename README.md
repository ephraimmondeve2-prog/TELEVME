# ONDES — Télé libre 📡

Agrégateur de **télévision gratuite et légale** pour la Côte d'Ivoire et l'espace francophone.
Application full-stack (Flask + HLS), prête à déployer sur Render.

> Un projet **VME**.

---

## Ce que fait l'application

- **305+ chaînes** publiques et librement diffusées (Côte d'Ivoire en priorité + 14 pays francophones + France), agrégées depuis le projet open-source **IPTV-org**.
- **Lecteur HLS** intégré (hls.js) avec mode **plein écran**.
- **Proxy HLS / CORS** côté serveur qui débloque les flux refusant la lecture directe dans le navigateur (bascule **automatique** en cas d'échec, ou **forçage manuel** via le bouton *Proxy*).
- **Guide des programmes (EPG)** : « En ce moment » + « À suivre », à partir de sources XMLTV.
- **Favoris** (sauvegardés localement), recherche, filtres par pays.
- 100 % légal : aucun abonnement contourné, uniquement des flux ouverts.

---

## Architecture

```
ondes-tv/
├── app.py              # Backend Flask : channels, proxy HLS, EPG, favoris (SQLite)
├── templates/
│   └── index.html      # Frontend (UI + lecteur + EPG + plein écran + PWA)
├── static/
│   ├── manifest.json   # Manifeste PWA
│   ├── sw.js           # Service worker (cache hors-ligne)
│   └── icons/          # Icônes de l'app (VME)
├── requirements.txt
├── render.yaml         # Déploiement Render (Infrastructure as Code)
├── Procfile            # Commande de démarrage gunicorn
└── runtime.txt         # Version Python
```

### API

| Route            | Rôle                                                                 |
|------------------|----------------------------------------------------------------------|
| `GET /`          | Interface web                                                        |
| `GET /api/channels` | Liste agrégée des chaînes (JSON, cache 12 h)                      |
| `GET /api/stream?url=` | Proxy d'une playlist HLS (`.m3u8`) — fetch + réécriture des segments |
| `GET /api/seg?url=`    | Proxy d'un segment / clé / init (streaming)                  |
| `GET /api/epg?id=&name=` | Programme en cours et à suivre pour une chaîne             |
| `GET\|POST /api/favs`  | Favoris synchronisés par code d'appareil                     |
| `GET /sw.js` · `/manifest.json` | Ressources PWA                                      |
| `GET /api/health`      | État du service                                              |

---

## Déploiement sur Render (gratuit)

### Option A — via `render.yaml` (recommandé)

1. Pousse ce dossier sur un dépôt **GitHub**.
2. Sur [render.com](https://render.com) → **New** → **Blueprint** → sélectionne ton dépôt.
   Render lit `render.yaml` et configure tout automatiquement.
3. Déploie. L'URL ressemblera à `https://ondes-tv.onrender.com`.

### Option B — manuelle

1. **New** → **Web Service** → connecte ton dépôt GitHub.
2. Paramètres :
   - **Runtime** : Python 3
   - **Build Command** : `pip install -r requirements.txt`
   - **Start Command** : `gunicorn app:app --workers 2 --threads 8 --timeout 120 --bind 0.0.0.0:$PORT`
3. (Optionnel) Variable d'environnement `EPG_SOURCES` (voir EPG ci-dessous).
4. **Create Web Service**.

> ⏱️ **Plan gratuit** : l'instance se met en veille après 15 min d'inactivité. Le premier
> chargement après une mise en veille prend ~30 s (démarrage + agrégation des chaînes), puis tout est rapide.

---

## Lancer en local

```bash
pip install -r requirements.txt
python app.py
# → http://localhost:5000
```

---

## Guide des programmes (EPG)

L'EPG lit une ou plusieurs sources **XMLTV** définies par la variable `EPG_SOURCES`
(URLs séparées par des virgules, `.gz` accepté). Par défaut, le guide France est activé :

```
EPG_SOURCES=https://epgshare01.online/epgshare01/epg_ripper_FR1.xml.gz
```

Tu peux en ajouter d'autres (ex. d'autres pays disponibles chez le même fournisseur) :

```
EPG_SOURCES=https://epgshare01.online/epgshare01/epg_ripper_FR1.xml.gz,https://epgshare01.online/epgshare01/epg_ripper_ZA1.xml.gz
```

> **À savoir :** les données EPG sont riches pour la France et les grandes chaînes
> internationales, mais rares pour beaucoup de chaînes africaines (peu de guides publics
> existent). Quand aucune donnée n'est trouvée, l'app affiche proprement
> « Programme non communiqué » — la lecture n'est jamais affectée.

---

## À propos du proxy

Lire de l'IPTV dans un navigateur échoue souvent à cause de l'absence d'en-têtes **CORS**
sur les flux. Le proxy serveur résout ce point :

- Il récupère la playlist `.m3u8`, **réécrit** chaque URL de segment, de sous-playlist,
  de clé AES et d'init-segment pour qu'elles repassent par le serveur.
- Il ajoute les en-têtes CORS et un *User-Agent* navigateur (certains flux l'exigent).
- Il **transmet les en-têtes spécifiques** de chaque flux (`Referer` / `User-Agent`
  issus des options `#EXTVLCOPT` des playlists) — ce qui débloque les chaînes qui
  refusent toute requête sans le bon référent. Ces chaînes passent automatiquement par le proxy.
- Le frontend tente d'abord la lecture **directe** (plus légère pour le serveur), puis
  **bascule automatiquement** vers le proxy si la lecture échoue.

Limites : certaines chaînes restent indisponibles (hors ligne, restriction géographique
stricte, DRM). C'est inhérent aux flux publics.

---

## Installation sur mobile (PWA)

ONDES est une **Progressive Web App** : installable comme une vraie application,
sans passer par un store.

- **Android / Chrome** : ouvre l'URL → menu ⋮ → *Installer l'application* (ou *Ajouter à l'écran d'accueil*).
- **iPhone / Safari** : bouton Partager → *Sur l'écran d'accueil*.

L'app s'ouvre alors en plein écran avec son icône, et le *service worker* met en
cache l'interface pour un **lancement même hors-ligne** (les flux vidéo, eux,
nécessitent toujours une connexion).

## Synchronisation des favoris

Chaque appareil reçoit un **code de synchronisation** (visible via « ⟳ synchroniser
mes favoris »). Pour retrouver tes favoris sur un autre appareil, saisis-y ce code :
les listes fusionnent automatiquement.

> Sur le **plan gratuit**, le stockage est éphémère : la sync fonctionne mais se
> réinitialise à chaque redéploiement. Pour la rendre **permanente**, passe en plan
> *Starter* et active un disque persistant (bloc commenté dans `render.yaml` + variable
> `DATA_DIR=/data`). Sans serveur de stockage, les favoris restent quand même
> sauvegardés localement sur l'appareil.

## Rappels de programmes

Dans le guide (« À suivre »), chaque programme a une **cloche** 🔔 : touche-la pour
recevoir une **notification** une minute avant le début. Les rappels sont locaux
(aucune donnée envoyée), sauvegardés sur l'appareil et **ré-armés au lancement**.

> Ils se déclenchent de façon fiable quand l'app est ouverte ou installée (PWA) et
> active en arrière-plan. Des notifications « push » même app totalement fermée
> exigeraient un serveur toujours allumé (plan payant) — non couvert ici par choix de simplicité.

## Pistes d'évolution

- Cache Redis pour l'EPG et les playlists (multi-instances).
- Web Push (VAPID) pour des rappels même app fermée, sur serveur toujours actif.
- Page « mes rappels » récapitulant les notifications programmées.

---

*ONDES — un projet VME. Diffusion libre, pour tous.*
