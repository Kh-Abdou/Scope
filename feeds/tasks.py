from celery import shared_task
from .models import Feed, Item, Summary, SSEEvent, ItemEmbedding, IARequest
import requests
import feedparser
from django.utils import timezone
import os
import time
import json

# Groq API URLs
CHAT_URL = os.getenv('GROQ_CHAT_URL', 'https://api.groq.com/openai/v1/chat/completions')
EMBED_URL = os.getenv('GROQ_EMBED_URL', 'https://api.groq.com/openai/v1/embeddings')


def expand_query(query):
    """Génère des mots-clés techniques STRICTEMENT liés à la recherche."""
    api_key = os.getenv('GROQ_API_KEY')
    if not api_key:
        return [query]
    
    try:
        response = requests.post(
            CHAT_URL,
            headers={'Authorization': f'Bearer {api_key}', 'Content-Type': 'application/json'},
            json={
                'model': 'llama-3.3-70b-versatile',
                'messages': [
                    {'role': 'system', 'content': 'Tu es un expert technique. Génère 5 mots-clés en anglais ou français qui apparaissent obligatoirement dans un article traitant du sujet demandé. Pas de phrases, juste des mots séparés par des virgules.'},
                    {'role': 'user', 'content': f'Sujet : "{query}"'}
                ],
                'max_tokens': 50,
                'temperature': 0.2
            },
            timeout=10
        )
        response.raise_for_status()
        data = response.json()
        keywords_text = data['choices'][0]['message']['content'].strip()
        keywords_text = keywords_text.replace("Mots-clés :", "").replace("Keywords:", "")
        keywords = [k.strip() for k in keywords_text.split(',') if k.strip()]
        return keywords[:5] if keywords else [query]
    except (requests.RequestException, KeyError):
        return [query]




def get_relevance_score(title, content, query):
    api_key = os.getenv('GROQ_API_KEY')
    if not api_key:
        return 5.0 
    
    # On augmente un peu l'extrait pour plus de contexte (800 car.)
    excerpt = (content or "")[:800].replace('\n', ' ')
    
    # Prompt beaucoup plus directif pour éviter le hors-sujet
    system_instructions = (
        "Tu es un expert analyste en veille technologique. "
        f"Évalue si l'article est pertinent pour un utilisateur s'intéressant à : '{query}'.\n\n"
        "Barème de notation (0 à 10) :\n"
        f"- 9-10 : Le sujet central est '{query}' (Annonce majeure, test produit, décision stratégique).\n"
        f"- 7-8 : L'article traite d'un produit, d'une mise à jour logicielle ou d'une fonctionnalité spécifique de '{query}' (ex: une mise à jour d'app, un correctif de sécurité).\n"
        "- 5-6 : Le sujet est lié mais secondaire (ex: un concurrent qui compare son produit à l'original).\n"
        f"- 0-4 : Bruit ou hors-sujet. Le mot '{query}' est cité mais l'article parle d'autre chose (ex: actualité générale, publicité, ou simple mention en fin d'article).\n\n"
        "Réponds uniquement par un chiffre de 0 à 10."
    )
    
    try:
        response = requests.post(
            CHAT_URL,
            headers={'Authorization': f'Bearer {api_key}', 'Content-Type': 'application/json'},
            json={
                'model': 'llama-3.3-70b-versatile',
                'messages': [
                    {'role': 'system', 'content': system_instructions},
                    {'role': 'user', 'content': f"ARTICLE À JUGER :\nTitre : {title}\nContenu : {excerpt}"}
                ],
                'max_tokens': 5,
                'temperature': 0.1 # On reste très froid et logique
            },
            timeout=10
        )
        
        if response.status_code == 200:
            score_text = response.json()['choices'][0]['message']['content'].strip()
            import re
            match = re.search(r"(\d+(\.\d+)?)", score_text)
            if match:
                return float(match.group(1))
        return 0.0 # Par défaut si ça échoue, on ne montre pas l'article
    except:
        return 0.0


@shared_task
def fetch_feed(feed_id):
    try:
        # On récupère le flux
        feed = Feed.objects.get(pk=feed_id)
        # On définit un nom propre (le titre s'il existe, sinon l'URL)
        feed_display_name = feed.title if feed.title else feed.url
        
        # AFFICHAGE AU DÉBUT
        print(f"\n>>>> [ASPIRATION] : {feed_display_name}")
        
    except Feed.DoesNotExist:
        print(f">>>> ERREUR : Le flux {feed_id} n'existe pas.")
        return

    SSEEvent.objects.create(source='fetch', event_type='FETCH_STARTED', payload={'feed': feed.url})
    
    parsed = feedparser.parse(feed.url)
    new_items_count = 0
    
    for entry in parsed.entries:
        guid = entry.get('id') or entry.get('link')
        url = entry.get('link')
        title = entry.get('title', '')
        
        if Item.objects.filter(url=url).exists():
            continue  
            
        try:
            item, created = Item.objects.get_or_create(
                url=url, 
                defaults={
                    'feed': feed, 
                    'guid': guid, 
                    'title': title, 
                    'content': entry.get('summary', '')
                }
            )
            if created:
                SSEEvent.objects.create(source='fetch', event_type='FETCH_OK', payload={'feed': feed.url, 'item': url})
                new_items_count += 1
                # On ne met pas de sleep ici pour que ça aille plus vite si tu as beaucoup de flux
                # Ou garde-le si tu veux voir la progression lentement
               # time.sleep(0.5) 
        except Exception as e:
            SSEEvent.objects.create(source='fetch', event_type='FETCH_FAIL', payload={'feed': feed.url, 'error': str(e)})

    # AFFICHAGE À LA FIN
    print(f"--- Terminé : {new_items_count} nouveaux articles pour ce flux.")

    # ON AJOUTE CECI : C'est le signal pour l'UI
    SSEEvent.objects.create(
        source='fetch', 
        event_type='FETCH_COMPLETE', 
        payload={'feed_title': feed_display_name, 'count': new_items_count}
    )
    return new_items_count


@shared_task
def reset_failed_summaries():
    """Reset failed summaries and clear all items/embeddings for fresh start."""
    # Delete failed summaries
    failed_summaries = Summary.objects.filter(summary_text__icontains="Résumé non disponible")
    summary_count = failed_summaries.delete()[0]
    
    # Clear all items and embeddings for fresh start
    item_count = Item.objects.all().delete()[0]
    embedding_count = ItemEmbedding.objects.all().delete()[0]
    
    print(f"Deleted {summary_count} failed summaries, {item_count} items, {embedding_count} embeddings for fresh start.")
    return summary_count + item_count + embedding_count
    """Reset failed summaries and clear all items/embeddings for fresh start."""
    # Delete failed summaries
    failed_summaries = Summary.objects.filter(summary_text__icontains="Résumé non disponible")
    summary_count = failed_summaries.delete()[0]
    
    # Clear all items and embeddings for fresh start
    item_count = Item.objects.all().delete()[0]
    embedding_count = ItemEmbedding.objects.all().delete()[0]
    
    print(f"Deleted {summary_count} failed summaries, {item_count} items, {embedding_count} embeddings for fresh start.")
    return summary_count + item_count + embedding_count

@shared_task
def fetch_all_feeds_task():
    feeds = Feed.objects.all()
    total_new = 0
    
    for feed in feeds:
        count = fetch_feed(feed.id)
        if isinstance(count, int):
            total_new += count
            
    # CRUCIAL : C'est ce message que stream_notifications attend pour envoyer le toast
    SSEEvent.objects.create(
        source='fetch',
        event_type='FETCH_ALL_DONE',
        payload={'total': total_new}
    )
    return total_new