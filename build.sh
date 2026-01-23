#!/usr/bin/env bash
# exit on error
set -o errexit

# 1. Installer les dépendances
pip install -r requirements.txt

# 2. Collecter les fichiers statiques (Essentiel pour ton animation ws.js !)
python manage.py collectstatic --no-input

# 3. Appliquer les migrations
python manage.py migrate

# 4. Création automatique du superutilisateur
python manage.py shell << END
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'Amine547200!')
    print("Superuser created successfully")
END

# 5. Importation des feeds via la commande officielle (plus robuste que le script manuel)
if [ -f feeds_initial.json ]; then
    python manage.py loaddata feeds_initial.json
fi