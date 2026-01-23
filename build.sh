#!/usr/bin/env bash
# exit on error
set -o errexit

# 1. Installation
pip install -r requirements.txt

# 2. Statiques (Indispensable pour ton animation !)
python manage.py collectstatic --no-input

# 3. Base de données
python manage.py migrate

# Création automatique du superutilisateur via variable d'environnement
python manage.py shell << END
import os
from django.contrib.auth import get_user_model
User = get_user_model()
username = 'admin'
email = 'admin@example.com'
password = os.getenv('SUPERUSER_PASSWORD') # Récupère le MDP caché sur Render

if not User.objects.filter(username=username).exists():
    if password:
        User.objects.create_superuser(username, email, password)
        print("Superuser created successfully")
    else:
        print("Error: SUPERUSER_PASSWORD environment variable not set")
else:
    print("Superuser already exists")
END

# 5. Importation sécurisée : on ne crash pas si ça échoue
if [ -f feeds_initial.json ]; then
    echo "Démarrage de l'import des feeds..."
    python manage.py loaddata feeds_initial.json || echo "⚠️ L'import a échoué mais on continue le build."
fi


# Aspiration initiale des articles pendant le build
echo "Aspiration initiale des articles..."
python manage.py shell << END
from feeds.tasks import fetch_all_feeds_task
fetch_all_feeds_task.apply()
print("Aspiration terminée avec succès.")
END