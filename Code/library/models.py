from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone

class CustomUser(AbstractUser):
    
    class Role(models.TextChoices):
        MEMBER = 'member', 'Library Member'
        LIBRARIAN = 'librarian', 'Librarian'
        ADMIN = 'admin', 'System Administrator'
    
    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    membership_date = models.DateField(auto_now_add=True)
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.MEMBER
    )
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
    
    @property
    def is_member(self):
        return self.role == self.Role.MEMBER
    
    @property
    def is_librarian(self):
        return self.role == self.Role.LIBRARIAN
    
    @property
    def is_admin(self):
        return self.role == self.Role.ADMIN
    
    def can_manage_books(self):
        return self.role in [self.Role.LIBRARIAN, self.Role.ADMIN]
    
    def can_manage_users(self):
        return self.role == self.Role.ADMIN


class Book(models.Model):
    
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    isbn = models.CharField(max_length=13, unique=True)
    description = models.TextField(blank=True)
    publisher = models.CharField(max_length=100, blank=True)
    published_date = models.DateField(null=True, blank=True)
    page_count = models.PositiveIntegerField(null=True, blank=True)
    language = models.CharField(max_length=50, default='English')
    
    GENRE_CHOICES = [
        ('fiction', 'Fiction'),
        ('non-fiction', 'Non-Fiction'),
        ('science', 'Science'),
        ('technology', 'Technology'),
        ('history', 'History'),
        ('biography', 'Biography'),
        ('children', 'Children'),
        ('romance', 'Romance'),
        ('mystery', 'Mystery'),
        ('fantasy', 'Fantasy'),
        ('other', 'Other'),
    ]
    
    genre = models.CharField(
        max_length=20,
        choices=GENRE_CHOICES,
        default='fiction'
    )
    
    available = models.BooleanField(default=True)
    total_copies = models.PositiveIntegerField(default=1)
    available_copies = models.PositiveIntegerField(default=1)
    
    cover_image = models.ImageField(
        upload_to='book_covers/',
        null=True,
        blank=True,
        help_text='Upload book cover image'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.title
    
    def save(self, *args, **kwargs):
        if not self.pk: 
            self.available_copies = self.total_copies
        super().save(*args, **kwargs)


class Borrow(models.Model):

    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    borrow_date = models.DateField(auto_now_add=True)
    due_date = models.DateField()
    return_date = models.DateField(null=True, blank=True)
    returned = models.BooleanField(default=False)
    overdue = models.BooleanField(default=False)
    notes = models.TextField(blank=True)
    
    
    class Meta:
        ordering = ['-borrow_date']
        
    def __str__(self):
        return f"{self.user.username} - {self.book.title}"
    
    def save(self, *args, **kwargs):
        # Auto-set overdue status
        if not self.returned and self.due_date < timezone.now().date():
            self.overdue = True
        super().save(*args, **kwargs)
    