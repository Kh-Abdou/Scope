#!/usr/bin/env bash
# exit on error
set -o errexit

# 1. Installation
pip install -r requirements.txt

# 2. Statiques (Indispensable pour ton animation !)
python manage.py collectstatic --no-input

# 3. Base de données
python manage.py migrate

# 4. Superuser (On garde la version qui marche)
python manage.py shell << END
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'Amine547200!')
END

# 5. Importation sécurisée : on ne crash pas si ça échoue
if [ -f feeds_initial.json ]; then
    echo "Démarrage de l'import des feeds..."
    python manage.py loaddata feeds_initial.json || echo "⚠️ L'import a échoué mais on continue le build."
fi