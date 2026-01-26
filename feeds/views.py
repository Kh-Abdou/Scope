from django.shortcuts import render
from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from django.http import StreamingHttpResponse
from django.db.models import Q
from django.core.paginator import Paginator
from django.conf import settings
from .models import Feed, Item, Summary, SSEEvent, ItemEmbedding, Bookmark
from .serializers import FeedSerializer, ItemSerializer, SummarySerializer, SSEEventSerializer
from . import tasks
from difflib import SequenceMatcher
import json
import time
import requests
import os


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'feeds/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        request = self.request
        
        bookmarks = request.GET.get('bookmarks')
        query_param = request.GET.get('q')
        is_htmx = request.headers.get('HX-Request')
        page_number = request.GET.get('page', 1)

        # Nettoyage si on arrive sur la home sans paramètres
        if not is_htmx and not bookmarks == 'true' and not query_param:
            request.session.pop('last_search_q', None)
            request.session.pop('last_search_results', None)
            request.session.modified = True

        results_list = []
        is_bookmarks_mode = (bookmarks == 'true')

        if is_bookmarks_mode:
            items = Item.objects.filter(bookmarks__user=request.user).select_related('feed').order_by('-bookmarks__created_at')
            for item in items:
                results_list.append({
                    'id': item.id, 'title': item.title, 'url': item.url, 'score': 10.0,
                    'feed_title': getattr(item.feed, 'title', 'Flux RSS'), 'is_bookmarked': True
                })
        else:
            last_query = request.session.get('last_search_q')
            last_result_ids = request.session.get('last_search_results')
            
            if last_query and last_result_ids:
                items = Item.objects.filter(id__in=last_result_ids).select_related('feed')
                item_dict = {item.id: item for item in items}
                for item_id in last_result_ids:
                    if item_id in item_dict:
                        item = item_dict[item_id]
                        results_list.append({
                            'id': item.id, 'title': item.title, 'url': item.url,
                            'score': getattr(item, 'relevance_score', 0),
                            'feed_title': getattr(item.feed, 'title', 'Flux RSS'),
                            'is_bookmarked': Bookmark.objects.filter(user=request.user, item=item).exists()
                        })
                context['last_query'] = last_query

        paginator = Paginator(results_list, 9)
        page_obj = paginator.get_page(page_number)

        context.update({
            'initial_results': page_obj.object_list,
            'page_obj': page_obj,
            'is_bookmarks': is_bookmarks_mode,
        })
        return context

    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


import time
from django.http import StreamingHttpResponse

from rest_framework.response import Response

class TriggerFetchView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        from .tasks import fetch_all_feeds_task
        from django.middleware.csrf import get_token
        from django.http import HttpResponse
        
        # 1. On exécute l'aspiration (synchrone pour avoir le résultat immédiatement)
        total_new = fetch_all_feeds_task.apply().result
        csrf_token = get_token(request)

        # 2. On prépare la réponse : le bouton d'origine + le toast en "OOB"
        response_html = f"""
<button id="btn-veille-global"
        hx-post="/trigger_fetch/" 
        hx-target="#veille-container"
        hx-swap="innerHTML"
        hx-headers='{{"X-CSRFToken": "{csrf_token}"}}'
        class="w-full py-2.5 px-4 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl font-bold shadow-lg shadow-indigo-100 transition-all flex items-center justify-center space-x-2">
    <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
    </svg>
    <span class="text-sm">Lancer la veille</span>
</button>

<div id="toast-container" hx-swap-oob="beforeend">
    <div class="toast-item bg-white text-slate-800 p-4 rounded-xl shadow-2xl mb-3 flex items-center space-x-3 border-l-4 border-indigo-500 min-w-[300px] pointer-events-auto transition-all duration-500" 
         style="transform: translateX(100%); opacity: 0;">
        
        <div class="bg-indigo-50 p-2 rounded-lg">
            <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 text-indigo-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
        </div>

        <div>
            <p class="font-bold text-sm text-slate-900">Veille terminée</p>
            <p class="text-xs text-slate-500">{total_new} nouveaux articles ajoutés.</p>
        </div>
    </div>
</div>
"""
        return HttpResponse(response_html)
    

class FeedViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = Feed.objects.all().order_by('-created_at')
    serializer_class = FeedSerializer


class ItemViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = Item.objects.all().order_by('-published_at')
    serializer_class = ItemSerializer

from django.http import HttpResponse
from django.http import StreamingHttpResponse
from django.views.decorators.gzip import gzip_page
from django.utils.decorators import method_decorator


class SSELogsView(APIView):
    permission_classes = [IsAuthenticated]

    @method_decorator(gzip_page)
    def get(self, request):
        def event_stream():
            yield "data: Système Prêt\n\n"
        return StreamingHttpResponse(event_stream(), content_type='text/event-stream')


class SearchView(APIView):
    permission_classes = [IsAuthenticated]

    """Search endpoint accepting natural language query via ?q= or JSON {"q": "..."}

    Uses embeddings for semantic similarity if available, falls back to SequenceMatcher.
    Handles long/complex queries (phrases, questions, keywords).
    Implements session caching for consistent pagination.
    """

    def get(self, request):
        q = request.query_params.get('q') or request.data.get('q') if hasattr(request, 'data') else None
        show_bookmarks = request.GET.get('bookmarks') == 'true'
        force_recalc = request.query_params.get('force') == 'true'
        page_number = request.GET.get('page', 1)

        results = []
        message = None
        page_obj = None
        
        if q or show_bookmarks:
            if show_bookmarks:
                print('--- AFFICHAGE DES FAVORIS ---')
                bookmarked_items = Bookmark.objects.filter(user=request.user).select_related('item__feed').order_by('-created_at')
                scored_items = [(bookmark.item, 10.0) for bookmark in bookmarked_items]
            else:
                # --- FILTRE DE GARDE ANTI-BRUIT ---
                import re
                clean_q = q.strip() if q else ""
                
                # Bloque si : moins de 2 caractères OU ne contient aucune lettre/chiffre (ex: "???")
                if len(clean_q) < 2 or not re.search('[a-zA-Z0-9]', clean_q):
                    print(f"--- REQUÊTE BLOQUÉE (SANS SENS) : '{q}' ---")
                    # On renvoie une réponse vide immédiatement
                    return render(request, 'feeds/_results_partial.html', {
                        'results': [],
                        'message': "Veuillez entrer une recherche valide (lettres ou chiffres).",
                        'q': q,
                        'page_obj': None
                    })
                # Logique de recherche avec sécurité
                if q != request.session.get('last_search_q') or not request.session.get('last_search_results') or force_recalc:
                    print(f'--- NOUVELLE RECHERCHE : {q} ---')
                    
                    # 1. Expansion via IA
                    keywords = tasks.expand_query(q)
                    keywords = [kw for kw in keywords if len(kw.split()) <= 3]
                    print(f'--- MOTS-CLÉS IA : {keywords} ---')

                    # 2. Recherche Base de Données (Filtre SQL)
                    q_filter = (Q(title__icontains=q) | Q(content__icontains=q))
                    base_items = Item.objects.filter(q_filter).order_by('-published_at')

                    # Tentative avec expansion
                    expansion_filter = Q()
                    for kw in keywords:
                        expansion_filter |= Q(title__icontains=kw) | Q(content__icontains=kw)
                    
                    items = base_items.filter(expansion_filter)[:100]

                    # SÉCURITÉ : Si l'expansion est trop restrictive, on reprend la base large
                    if items.count() < 10:
                        print("--- Expansion trop stricte (<10 items), retour à la base large ---")
                        items = base_items[:100]

                    print(f'--- ITEMS À ANALYSER PAR L\'IA : {len(items)} ---')
                    
                    scored_items = []
                    for i, item in enumerate(items):
                        title = item.title or ''
                        
                        # Filtre anti-promotion
                        if any(word in title.lower() for word in ['promo', 'discount', 'coupon', 'off', 'promotion']):
                            continue
                        # --- NOUVELLE LOGIQUE DE BONUS ---
                        # On vérifie si le mot exact  est dans le titre
                        has_query_in_title = q.lower() in title.lower()
                        
                        # 3. Jugement de pertinence par l'IA (Groq)
                        score = tasks.get_relevance_score(title, item.content, q)
                        score = float(min(10, score))

                        # SI le mot est dans le titre mais que l'IA a mis 0, 
                        # on remonte le score à 7 (seuil de visibilité)
                        if has_query_in_title and score < 7:
                            print(f"   [BONUS TITRE] -> On remonte {title[:40]}... de {score} à 7.0")
                            score = 7.0
                        
                        # AFFICHAGE DANS TON TERMINAL
                        print(f"DEBUG IA : [{score}/10] -> {title[:60]}...")
                        
                        item.relevance_score = score
                        item.save()
                        
                        # On garde les articles avec une note de 6 minimum
                        if score >= 6:
                            scored_items.append((item, score))
                    
                    # Tri par score décroissant
                    scored_items.sort(key=lambda x: x[1], reverse=True)
                    
                    # Mise en cache session avec numéro de page
                    request.session['last_search_results'] = [item.id for item, score in scored_items]
                    request.session['last_search_q'] = q
                    request.session['last_search_page'] = 1
                    request.session.modified = True
                    
                    page_number = 1  # Reset à la page 1 pour nouvelle recherche
                else:
                    print('--- RÉCUPÉRATION DU CACHE ---')
                    ids = request.session['last_search_results']
                    items = Item.objects.filter(id__in=ids).select_related('feed')
                    item_dict = {item.id: item for item in items}
                    scored_items = [(item_dict[item_id], item_dict[item_id].relevance_score) for item_id in ids if item_id in item_dict]

            # Pagination des résultats (20 par page)
            paginator = Paginator(scored_items, 20)
            page_obj = paginator.get_page(page_number)
            
            # Sauvegarder le numéro de page en session
            request.session['last_search_page'] = int(page_number)
            request.session.modified = True
            
            results = [
                {
                    'id': item.id,
                    'title': item.title,
                    'url': item.url,
                    'score': score,
                    'feed_title': getattr(item.feed, 'title', '') if hasattr(item, 'feed') else '',
                    'is_bookmarked': Bookmark.objects.filter(user=request.user, item=item).exists()
                }
                for item, score in page_obj.object_list
            ]
            
            message = f'{paginator.count} articles pertinents trouvés pour "{q}".' if q else f'{paginator.count} favoris.'

        # Retour HTMX ou JSON
        if request.META.get('HTTP_HX_REQUEST'):
            return render(request, 'feeds/_results_partial.html', {
                'results': results,
                'message': message,
                'page_obj': page_obj,
                'q': q
            })

        return Response({'query': q, 'results': results, 'message': message})


class ToggleBookmarkView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, item_id):
        try:
            item = Item.objects.get(id=item_id)
        except Item.DoesNotExist:
            return Response({'error': 'Article non trouvé'}, status=404)

        bookmark, created = Bookmark.objects.get_or_create(user=request.user, item=item)
        if not created:
            bookmark.delete()
            is_bookmarked = False
        else:
            is_bookmarked = True

        # Return the updated star icon
        star_class = 'text-yellow-500' if is_bookmarked else 'text-gray-400'
        return render(request, 'feeds/_bookmark_star.html', {
            'item_id': item_id,
            'is_bookmarked': is_bookmarked,
            'star_class': star_class
        })


class SummarizeView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, item_id):
        try:
            item = Item.objects.get(id=item_id)
        except Item.DoesNotExist:
            return Response({'error': 'Article non trouvé'}, status=404)

        # Get article content
        content = item.content or item.title
        if not content:
            return Response({'error': 'Contenu non disponible'}, status=400)

        # Generate summary using Groq
        try:
            api_key = os.getenv('GROQ_API_KEY') or getattr(settings, 'GROQ_API_KEY', None)
            if not api_key:
                summary = "Clé API Groq non configurée."
            else:
                response = requests.post(
                    'https://api.groq.com/openai/v1/chat/completions',
                    headers={'Authorization': f'Bearer {api_key}', 'Content-Type': 'application/json'},
                    json={
                        'model': 'llama-3.3-70b-versatile',
                        'messages': [
                            {'role': 'user', 'content': f"Résume cet article en exactement 2 phrases concises et informatives :\n\n{content[:2000]}"}
                        ],
                        'max_tokens': 150,
                        'temperature': 0.3
                    },
                    timeout=15
                )
                if response.status_code == 429:
                    summary = "Limite de taux atteinte. Réessayez plus tard."
                else:
                    response.raise_for_status()
                    data = response.json()
                    summary = data['choices'][0]['message']['content'].strip()
            
        except Exception as e:
            summary = "Erreur lors de la génération du résumé."

        # Return the summary to display in the card
        return render(request, 'feeds/_summary_display.html', {
            'summary': summary,
            'item_id': item_id
        })


from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.shortcuts import redirect

def signup(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')  # Redirect to dashboard after signup
    else:
        form = UserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})

import time
from django.http import StreamingHttpResponse
from .models import SSEEvent

def stream_notifications(request):
    def event_stream():
        # Import local pour éviter les problèmes au démarrage
        from .tasks import fetch_all_feeds_task
        
        # 1. Padding pour forcer le navigateur à ouvrir la connexion
        yield " " * 1024 + "\n"
        
        try:
            # 2. On exécute l'aspiration et on récupère le total
            # .apply().result attend la fin réelle de la fonction
            total_new = fetch_all_feeds_task.apply().result
            
            # 3. On envoie le toast HTML
            yield (
                f'<div id="toast-container" hx-swap-oob="beforeend">'
                f'  <div class="toast-item bg-indigo-600 text-white p-4 rounded-lg shadow-xl flex items-center space-x-3 min-w-[280px] mb-3 border border-indigo-400">'
                f'    <div class="text-xl">✅</div>'
                f'    <div class="flex-1">'
                f'      <p class="font-bold text-sm text-white">Veille terminée</p>'
                f'      <p class="text-xs text-indigo-100">{total_new} nouveaux articles récupérés.</p>'
                f'    </div>'
                f'  </div>'
                f'</div>\n'
            )
        except Exception as e:
            # En cas d'erreur, on prévient quand même l'utilisateur
            yield f'<div id="toast-container" hx-swap-oob="beforeend"><div class="toast-item bg-red-500 text-white p-4 rounded-lg">Erreur lors de la veille.</div></div>\n'
        
        # 4. CRUCIAL : On envoie le script pour débloquer le bouton
        yield '<script>if(window.resetVeilleButton) { resetVeilleButton(); }</script>\n'

    return StreamingHttpResponse(event_stream(), content_type='text/html')