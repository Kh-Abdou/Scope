#!/usr/bin/env bash
# exit on error
set -o errexit

# 1. Installation
pip install -r requirements.txt

# 2. Statiques (Crucial pour ton animation avec reflow forcé !)
python manage.py collectstatic --no-input

# 3. Base de données
python manage.py migrate

# 4. Superuser (On garde la version sécurisée)
python manage.py shell << END
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'Amine547200!')
    print("Superuser created successfully")
END

# 5. ON COMMENTE L'IMPORT POUR CE PUSH
# python manage.py loaddata feeds_initial.json