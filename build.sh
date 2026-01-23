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