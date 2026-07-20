from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('books/', views.book_list, name='books'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('add-book/', views.add_book, name='add_book'),
    path('profile/', views.profile_view, name='profile'), # NEW ROUTE
    path('register/', views.register_view, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('request-exchange/<int:book_id>/', views.request_exchange, name='request_exchange'),
    path('manage-request/<int:request_id>/<str:action>/', views.manage_request, name='manage_request'),
]