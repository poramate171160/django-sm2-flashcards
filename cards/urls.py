from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('subjects/', views.subject_list, name='subject_list'),
    path('subject/<int:subject_id>/decks/', views.deck_list, name='deck_list'),
    path('deck/<int:deck_id>/cards/', views.card_list, name='card_list'),
    
    # ระบบทบทวน SM-2
    path('review/', views.review_list, name='review_list'),
    path('deck/<int:deck_id>/review/', views.start_review, name='start_review'),
    path('review/<int:review_id>/check/', views.check_answer, name='check_answer'),
]
