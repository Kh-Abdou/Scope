# 🚀 Scope - La Veille IA Intelligente

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Framework-Django-092e20.svg)](https://www.djangoproject.com/)
[![Tailwind](https://img.shields.io/badge/Design-TailwindCSS-38bdf8.svg)](https://tailwindcss.com/)
[![Model](https://img.shields.io/badge/AI-Llama--3.1--8b--instant-indigo.svg)](https://groq.com/)

**Scope** est une plateforme de veille informationnelle de nouvelle génération. Elle transforme le flux brut des flux RSS en une base de connaissances structurée, filtrée par intelligence artificielle et accessible en langage naturel.

---

### 🌐 Version en ligne
**Découvrez l'application en direct : [https://scope-nu7k.onrender.com/](https://scope-nu7k.onrender.com/)**

---

## 💡 Pourquoi Scope ?

L'idée de Scope est née d'un constat flagrant : **l'infobésité numérique**. Aujourd'hui, un utilisateur perd un temps précieux à trier manuellement des dizaines d'articles pour n'en trouver qu'un ou deux réellement pertinents.

* **❌ Bruit informationnel :** On perd un temps fou à ouvrir des articles qui mentionnent un sujet sans vraiment le traiter.
* **❌ Pollution publicitaire :** Les flux RSS classiques sont envahis de publicités, de contenus sponsorisés et d'offres promotionnelles ("codes promos", "réductions").
* **❌ Coût élevé :** Les solutions comme *Feedly* réservent leurs filtres IA à des abonnements payants onéreux.
* **❌ Échec de la recherche classique :** On ne tombe pas forcément sur ce qu'on cherche malgré la présence de mots-clés.

**Scope** démocratise l'accès à la veille de haute qualité en utilisant des modèles de langage de pointe (LLM) pour supprimer les distractions et ne garder que la valeur ajoutée.

---

## ✨ Fonctionnalités Clés

### 🧠 Intelligence Sémantique
Contrairement à une recherche classique, Scope comprend l'**intention**. Grâce aux *embeddings*, si vous cherchez "Calcul quantique", le système trouvera les articles pertinents même s'ils utilisent des termes techniques différents non présents dans votre requête initiale.

### 🔍 Filtrage & Scoring
Chaque article est analysé par l'IA et reçoit une note de pertinence sur 10. Seuls les contenus réellement informatifs (score $\geq 6$) sont mis en avant. Les publicités sont automatiquement détectées et ignorées.

### 📝 Résumés Automatiques
Plus besoin de lire 10 minutes pour comprendre un article. En un clic, obtenez une synthèse concise et pertinente générée par **Llama-3.1-8b-instant**.

### ⚡ Interface Ultra-Réactive
Utilisation massive de **HTMX** pour une expérience "Zéro Rechargement". Un système de notifications "Toasts" fluides apparaît en haut à droite pour confirmer la fin des opérations de veille.

---

## 🖥️ Utilisation

### 1. Configuration des sources
Ajoutez vos flux RSS favoris via l'interface d'administration. Scope supporte tout flux standard (Atom/RSS).

### 2. Lancer une veille
Cliquez sur le bouton **🚀 Lancer la veille** dans la barre latérale. 
* L'IA parcourt vos sources en arrière-plan.
* Elle nettoie le contenu (ad-block intelligent).
* Une notification blanche élégante en haut à droite vous informe du nombre d'articles ajoutés.

### 3. Recherche en Langage Naturel
Utilisez la barre de recherche pour poser de vraies questions :
* *Exemple : "Quelles sont les dernières avancées sur les batteries au sodium ?"*
* Le système compare la proximité sémantique pour vous répondre.

### 4. Gestion des favoris
Sauvegardez vos pépites avec l'étoile ⭐ pour les retrouver instantanément dans votre section dédiée.

---

## 🛠️ Stack Technique

| Composant | Technologie |
| :--- | :--- |
| **Backend** | Django (Python) / Django Rest Framework |
| **Frontend** | Tailwind CSS / HTMX |
| **Assets & Media** | **WhiteNoise** (Compression et service des fichiers statiques) |
| **Modèle IA** | **llama-3.1-8b-instant** (via Groq API) |
| **Base de Données** | **PostgreSQL** (Vector search / pgvector) |
| **Tâches de fond** | Celery / Redis |

---

## 🚀 Installation Rapide

1.  **Cloner le projet**
    ```bash
    git clone [https://github.com/Kh-Abdou/Scope.git](https://github.com/Kh-Abdou/Scope.git)
    cd Scope
    ```

2.  **Variables d'environnement**
    Créez un fichier `.env` :
    ```env
    GROQ_API_KEY=votre_cle_ici
    DATABASE_URL=votre_db_url_postgresql
    ```

3.  **Lancer avec Docker**
    ```bash
    docker-compose up --build
    ```

---

## 🎯 Thématiques de Recherche (Optimisation)

L'instance actuelle de **Scope** utilise un plan gratuit pour la récupération des données. Afin de garantir la pertinence des résultats, la veille est concentrée sur un ensemble de flux RSS stratégiques. 

Pour obtenir les meilleurs résultats, nous vous recommandons d'orienter vos recherches vers les thématiques suivantes :

| Catégorie | Sujets clés | Sources principales |
| :--- | :--- | :--- |
| **IA & Data** | Intelligence Artificielle, Deep Learning, LLMs, Éthique | OpenAI, DeepMind, ArXiv, ActuIA, The Gradient |
| **Tech & Innovation** | Cloud, Développement, Hardware, Futurisme | Wired, TechCrunch, MIT Tech Review, Google Blog |
| **Sciences & Espace** | Neurosciences, NASA, Physique, Recherche CNRS | Nature, ScienceDaily, Quanta Magazine, Ciel & Espace |
| **Société & Design** | Économie, Urbanisme, Design industriel, Idées | Le Monde, Les Echos, Journal du Design, Courrier International |

> **Note :** Si vous effectuez une recherche hors de ces domaines (ex: sport, cuisine locale), il est possible que peu de résultats soient retournés car le moteur ne "scanne" que les sources listées ci-dessus.

## ⚠️ Remarques sur les performances & déploiement

> [!IMPORTANT]
> **Temps de traitement :** Scope utilise le modèle **llama-3.1-8b-instant** via une infrastructure d'IA gratuite. En conséquence, les temps de traitement pour l'aspiration des articles ou la recherche sémantique peuvent être relativement longs. Ce temps est nécessaire pour garantir une analyse contextuelle profonde et un filtrage de qualité supérieure.
>
> **Infrastructure de déploiement :** Le projet est optimisé pour être hébergé sur le plan **Free de Render**. 
> * **Lien du site :** [https://scope-nu7k.onrender.com/](https://scope-nu7k.onrender.com/)
> * **Mise en veille :** Le service peut nécessiter environ 50 secondes pour redémarrer après une période d'inactivité.
> * **Timeouts :** Lors d'aspiration de flux massifs, les limites de temps de réponse du serveur gratuit peuvent être atteintes. Le système gère ces contraintes en traitant les flux de manière séquentielle.

---
## 🤝 Contribution
Les contributions sont les bienvenues ! N'hésitez pas à ouvrir une *Issue* ou à proposer une *Pull Request*.
