import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from datetime import date
from .models import Subject, Deck, Card, Review


def home(request):
    return render(request, 'home.html')


def subject_list(request):
    subjects = Subject.objects.all()
    return render(request, 'subject_list.html', {'subjects': subjects})


def deck_list(request, subject_id):
    subject = get_object_or_404(Subject, id=subject_id)
    decks = Deck.objects.filter(subject=subject)
    return render(request, 'deck_list.html', {'subject': subject, 'decks': decks})


def card_list(request, deck_id):
    deck = get_object_or_404(Deck, id=deck_id)
    cards = Card.objects.filter(deck=deck)
    return render(request, 'card_list.html', {'deck': deck, 'cards': cards})


# ==========================================
# ระบบทบทวน + SM-2
# ==========================================
@login_required
def review_list(request):
    """แสดงรายการบัตรคำที่ถึงเวลาต้องทบทวนวันนี้"""
    due_reviews = Review.objects.filter(
        user=request.user,
        next_review_date__lte=date.today()
    ).select_related('card', 'card__deck')
    
    decks_due = {}
    for r in due_reviews:
        deck_name = r.card.deck.name
        if deck_name not in decks_due:
            decks_due[deck_name] = []
        decks_due[deck_name].append(r)
    
    context = {
        'due_count': due_reviews.count(),
        'decks_due': decks_due,
        'today': date.today()
    }
    return render(request, 'cards/review_list.html', context)


@login_required
def start_review(request, deck_id):
    """เริ่มทบทวนบัตรคำในชุดที่เลือก"""
    deck = get_object_or_404(Deck, id=deck_id)
    
    # ดึงบัตรคำที่มีอยู่ในชุดนี้
    all_cards = Card.objects.filter(deck=deck)
    
    # สร้าง Review record ถ้ายังไม่มี
    for card in all_cards:
        Review.objects.get_or_create(
            user=request.user,
            card=card,
            defaults={}
        )
    
    # ดึงเฉพาะบัตรที่ถึงเวลาทบทวน
    reviews = list(Review.objects.filter(
        user=request.user,
        card__deck=deck,
        next_review_date__lte=date.today()
    ).select_related('card'))
    
    # สร้างข้อมูล JSON ส่งให้หน้าเว็บ
    cards_list = []
    for r in reviews:
        cards_list.append({
            'id': r.id,
            'question': r.card.question,
            'a': r.card.option_a,
            'b': r.card.option_b,
            'c': r.card.option_c,
            'd': r.card.option_d,
            'correct': r.card.correct_answer
        })
    
    context = {
        'deck': deck,
        'reviews': reviews,
        'total': len(reviews),
        'cards_json': json.dumps(cards_list)
    }
    return render(request, 'cards/review.html', context)


@login_required
def check_answer(request, review_id):
    """ตรวจคำตอบและบันทึกคะแนน SM-2"""
    if request.method == 'POST':
        review = get_object_or_404(Review, id=review_id, user=request.user)
        user_answer = request.POST.get('answer', '').upper()
        correct_answer = review.card.correct_answer
        
        is_correct = (user_answer == correct_answer)
        
        # ถ้าตอบถูก ให้ผู้ใช้ให้คะแนนความจำ (3-5)
        # ถ้าตอบผิด ให้คะแนน 0 อัตโนมัติ
        if is_correct:
            quality = int(request.POST.get('quality', 3))
        else:
            quality = 0
        
        review.process_review(quality)
        
        return JsonResponse({
            'success': True,
            'is_correct': is_correct,
            'next_review': review.next_review_date.strftime('%d/%m/%Y')
        })
    return JsonResponse({'success': False})
