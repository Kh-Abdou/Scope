#!/usr/bin/env bash
# exit on error
set -o errexit

# Installer les dépendances
pip install -r requirements.txt

# Collecter les fichiers statiques (Important pour tes animations JS/CSS !)
python manage.py collectstatic --no-input

# Appliquer les migrations de la base de données
python manage.py migrate

# Création automatique du superutilisateur
# Remplace 'admin', 'admin@example.com' et 'TonMotDePasse' par ce que tu veux
python manage.py shell << END
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'Amine547200!')
    print("Superuser created successfully")
else:
    print("Superuser already exists")
END

# Script d'injection massive de feeds
python manage.py shell << END
import json
import os
from feeds.models import Feed

json_file = 'feeds_initial.json'

if os.path.exists(json_file):
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
        count = 0
        for entry in data:
            # On récupère les champs peu importe le format du dump
            fields = entry.get('fields', entry) 
            title = fields.get('title')
            url = fields.get('url')
            
            if url:
                obj, created = Feed.objects.get_or_create(
                    url=url,
                    defaults={'title': title or "Sans titre"}
                )
                if created:
                    count += 1
        print(f"✅ Injection terminée : {count} nouveaux flux ajoutés.")
else:
    print("⚠️ Fichier feeds_initial.json introuvable, injection annulée.")
END