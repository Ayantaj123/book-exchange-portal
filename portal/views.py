from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from .models import Book, ExchangeRequest, UserProfile
from .forms import BookForm, UserProfileForm

def home(request):
    return render(request, 'home.html')

def book_list(request):
    query = request.GET.get('q', '')
    genre_filter = request.GET.get('genre', '')
    
    books = Book.objects.filter(is_available=True).order_by('-added_on')
    
    if query:
        books = books.filter(Q(title__icontains=query) | Q(author__icontains=query))
        
    if genre_filter:
        books = books.filter(genre=genre_filter)
        
    genres = [choice[0] for choice in Book.GENRE_CHOICES]
        
    return render(request, 'books.html', {
        'books': books, 
        'query': query, 
        'genres': genres, 
        'selected_genre': genre_filter
    })

@login_required
def dashboard(request):
    user_books = Book.objects.filter(owner=request.user).order_by('-added_on')
    incoming_requests = ExchangeRequest.objects.filter(book__owner=request.user, status='Pending')
    outgoing_requests = ExchangeRequest.objects.filter(requester=request.user, status='Pending')
    accepted_incoming = ExchangeRequest.objects.filter(book__owner=request.user, status='Accepted')
    accepted_outgoing = ExchangeRequest.objects.filter(requester=request.user, status='Accepted')
    
    context = {
        'user_books': user_books,
        'incoming_requests': incoming_requests,
        'outgoing_requests': outgoing_requests,
        'accepted_incoming': accepted_incoming,
        'accepted_outgoing': accepted_outgoing,
    }
    return render(request, 'dashboard.html', context)

@login_required
def add_book(request):
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES)
        if form.is_valid():
            book = form.save(commit=False)
            book.owner = request.user
            book.save()
            messages.success(request, "Your book has been listed successfully!")
            return redirect('dashboard')
    else:
        form = BookForm()
    return render(request, 'add_book.html', {'form': form})

@login_required
def profile_view(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated.")
            return redirect('profile')
    else:
        form = UserProfileForm(instance=profile)
        
    return render(request, 'profile.html', {'form': form, 'profile': profile})

def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProfile.objects.create(user=user)
            login(request, user)
            messages.success(request, "Account created! Welcome to BookExchange.")
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'register.html', {'form': form})

@login_required
def request_exchange(request, book_id):
    if request.method == 'POST':
        book = get_object_or_404(Book, id=book_id)
        if book.owner != request.user:
            ExchangeRequest.objects.get_or_create(book=book, requester=request.user)
            
            # AJAX Response
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'status': 'success', 'message': f"Request sent for '{book.title}'!"})
            
            # Standard Fallback Response
            messages.success(request, f"You have requested to exchange '{book.title}'.")
        else:
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'status': 'error', 'message': "You cannot request your own book."}, status=400)
            messages.error(request, "You cannot request your own book.")
            
    return redirect('books')

@login_required
def manage_request(request, request_id, action):
    if request.method == 'POST':
        exchange_req = get_object_or_404(ExchangeRequest, id=request_id)
        
        if exchange_req.book.owner == request.user:
            if action == 'accept':
                exchange_req.status = 'Accepted'
                exchange_req.book.is_available = False 
                exchange_req.book.save()
                messages.success(request, f"You accepted the request from {exchange_req.requester.username}.")
            elif action == 'reject':
                exchange_req.status = 'Rejected'
                messages.info(request, f"You rejected the request for '{exchange_req.book.title}'.")
            exchange_req.save()
            
    return redirect('dashboard')