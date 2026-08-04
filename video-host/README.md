# Hébergeur vidéo minimaliste

Site ultra-simple pour héberger des vidéos accessibles uniquement par un lien unique.

## Fonctionnalités

- Upload protégé par mot de passe (toi seul peux poster)
- Lien unique généré pour chaque vidéo (`/v/xxxxxx`)
- Aucun listing public des vidéos
- Interface ultra-minimaliste (noir / blanc)
- Formats acceptés : mp4, webm, mov, mkv, avi, m4v
- Taille max : 500 Mo (modifiable)

## Installation

```bash
cd video-host
python -m venv venv
source venv/bin/activate   # Windows : venv\Scripts\activate
pip install -r requirements.txt
```

## Configuration

1. Ouvre `app.py`
2. Change le mot de passe :
   ```python
   ADMIN_PASSWORD_HASH = generate_password_hash("ton_vrai_mot_de_passe")
   ```
3. (Optionnel) Change `MAX_CONTENT_LENGTH` et `ALLOWED_EXTENSIONS`

## Lancement local

```bash
python app.py
```

Ouvre http://localhost:5000

- Page d’accueil → bouton de connexion
- Upload → tu reçois un lien unique
- Le lien ressemble à : `http://localhost:5000/v/AbCdEfGhIjKl`

## Déploiement (recommandé)

### Option simple : Railway / Render / Fly.io

1. Crée un compte sur [Railway](https://railway.app) ou [Render](https://render.com)
2. Connecte ton repo GitHub (ou déploie directement)
3. Ajoute une variable d’environnement si besoin
4. Pour un volume persistant (sinon les vidéos disparaissent au redémarrage) :
   - Sur Railway : ajoute un Volume monté sur `/app/uploads`
   - Sur Render : utilise un Disk

### Avec Gunicorn (production)

```bash
pip install gunicorn
gunicorn -w 2 -b 0.0.0.0:5000 app:app
```

### Derrière Nginx (exemple)

```nginx
server {
    listen 80;
    server_name ton-domaine.com;

    client_max_body_size 500M;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## Sécurité notes

- Change **absolument** le mot de passe et le `secret_key`
- Les liens sont non-énumérables (12 caractères aléatoires URL-safe)
- Pas de base de données = zéro complexité
- Les fichiers sont servis directement depuis le dossier `uploads/`

## Suppression d’une vidéo

Il suffit de supprimer le fichier correspondant dans le dossier `uploads/` (le nom commence par l’ID du lien).

---

Fait pour être le plus simple possible.
