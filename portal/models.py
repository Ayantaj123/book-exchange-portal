from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    location = models.CharField(max_length=255, blank=True, help_text="E.g., Pune, Maharashtra")
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"

class Book(models.Model):
    GENRE_CHOICES = (
        ('Fiction', 'Fiction'),
        ('Non-Fiction', 'Non-Fiction'),
        ('Sci-Fi & Fantasy', 'Sci-Fi & Fantasy'),
        ('Mystery & Thriller', 'Mystery & Thriller'),
        ('Technology & Programming', 'Technology & Programming'),
        ('Biography', 'Biography'),
        ('Other', 'Other'),
    )

    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255)
    description = models.TextField()
    genre = models.CharField(max_length=50, choices=GENRE_CHOICES, default='Other')
    cover_image = models.ImageField(upload_to='book_covers/', blank=True, null=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='books')
    is_available = models.BooleanField(default=True)
    added_on = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} by {self.author}"

class ExchangeRequest(models.Model):
    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Accepted', 'Accepted'),
        ('Rejected', 'Rejected'),
    )
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='exchange_requests')
    requester = models.ForeignKey(User, on_delete=models.CASCADE, related_name='requests_made')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.requester.username} requested '{self.book.title}'"