from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import CustomUser, Book, Borrow

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_staff', 'is_active')
    list_filter = ('role', 'is_active', 'membership_date')
    fieldsets = UserAdmin.fieldsets + (
        ('Library Information', {
            'fields': (
                'phone', 'address', 'date_of_birth', 
                'membership_date', 'role'
            )
        }),
    )
    search_fields = ('username', 'email', 'first_name', 'last_name')
    readonly_fields = ("membership_date",)

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'genre', 'available', 'available_copies')
    list_filter = ('genre', 'available', 'language', 'created_at')
    search_fields = ('title', 'author', 'isbn', 'publisher')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'author', 'isbn', 'description', 'cover_image')
        }),
        ('Publication Details', {
            'fields': ('publisher', 'published_date', 'page_count', 'language', 'genre')
        }),
        ('Inventory', {
            'fields': ('total_copies', 'available_copies', 'available')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )

@admin.register(Borrow)
class BorrowAdmin(admin.ModelAdmin):
    list_display = ('book', 'user', 'borrow_date', 'due_date', 'return_date', 'returned', 'overdue')
    list_filter = ('returned', 'overdue', 'borrow_date')
    search_fields = ('book__title', 'user__username')
    readonly_fields = ('borrow_date',)