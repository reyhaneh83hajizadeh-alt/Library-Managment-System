from django.views.generic import CreateView,ListView,DetailView,UpdateView,DeleteView,TemplateView, View
from django.db import models 
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.shortcuts import get_object_or_404, redirect

from datetime import date, timedelta

from .models import Book, Borrow, CustomUser
from .forms import UserRegistrationForm, BorrowCreateForm


class BookCreateView(CreateView):

    model = Book
    fields = []

class BookListView(ListView):
    model = Book
    template_name = 'library/index.html'
    context_object_name = 'posts_list'
    paginate_by = 12 

    def get_queryset(self):
        queryset = Book.objects.all()  
        
        # Handle genre filter
        genre_filter = self.request.GET.get('genre')
        if genre_filter:
            queryset = queryset.filter(genre=genre_filter)
        
        # Handle search
        search_query = self.request.GET.get('q')
        if search_query:
            queryset = queryset.filter(
                Q(title__icontains=search_query) |
                Q(author__icontains=search_query) |
                Q(genre__icontains=search_query)
            )

        queryset = queryset.order_by('-available_copies', 'title')
        
        return queryset   

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['current_genre'] = self.request.GET.get('genre', '')
        context['search_query'] = self.request.GET.get('q', '')
        return context

# admin section

class ManagerDashboardView(LoginRequiredMixin,TemplateView):
    template_name = 'library/manager_dashboard.html'

    def dispatch(self, request, *args, **kwargs):
        # Check if user is a library manager
        if not request.user.is_authenticated:
            return redirect(reverse_lazy('book-list'))
        
    
        if request.user.role not in ['librarian', 'admin']:
            return redirect(reverse_lazy('book-list'))
        return super().dispatch(request, *args, **kwargs)
    

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        from datetime import date, timedelta
        today = date.today()
        last_7_days = today - timedelta(days=7)
        
        context.update({
            'total_books': Book.objects.count(),
            'available_books': Book.objects.filter(available=True).count(),
            'total_users': CustomUser.objects.count(),
            'active_borrows': Borrow.objects.filter(returned=False).count(),
            'overdue_count': Borrow.objects.filter(returned=False, overdue=True).count(),
            'recent_borrows': Borrow.objects.filter(borrow_date__gte=last_7_days).count(),
        })
        
        return context
    

class BookCreateView(LoginRequiredMixin, CreateView):
    model = Book
    template_name = 'library/book_form.html'
    fields = ('title', 'author', 'isbn', 'description', 'publisher', 
              'published_date', 'page_count', 'genre', 
              'total_copies', 'cover_image')
    success_url = reverse_lazy('manager-dashboard')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['books_active'] = True  
        return context
    
    def dispatch(self, request, *args, **kwargs):
        # Only managers/admins can add books
        if not request.user.is_authenticated or request.user.role not in ['librarian', 'admin']:
            return redirect('book-list')
        return super().dispatch(request, *args, **kwargs)
    
    def form_valid(self, form):
        return super().form_valid(form)
    

class BookUpdateView(LoginRequiredMixin, UpdateView):
    model = Book
    template_name = 'library/book_form.html'
    fields = ('title', 'author', 'isbn', 'description', 'publisher', 
              'published_date', 'genre', 
              'total_copies',  'cover_image') #'available',
    success_url = reverse_lazy('manager-dashboard')
    

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['books_active'] = True  
        return context
    
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated or request.user.role not in ['librarian', 'admin']:
            return redirect('book-list')
        return super().dispatch(request, *args, **kwargs)
    
    def form_valid(self, form):
        return super().form_valid(form)
    
class BookDeleteView(LoginRequiredMixin, DeleteView):
    model = Book
    template_name = 'library/book_confirm_delete.html'
    success_url = reverse_lazy('manager-dashboard')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['books_active'] = True
        return context
    
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated or request.user.role not in ['librarian', 'admin']:
            return redirect('book-list')
        return super().dispatch(request, *args, **kwargs)
    
    def delete(self, request, *args, **kwargs):
        return super().delete(request, *args, **kwargs)


class ManagerBookListView(LoginRequiredMixin, ListView):
    model = Book
    template_name = 'library/book_list.html'
    context_object_name = 'books'
    paginate_by = 10
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['books_active'] = True
        return context
    
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated or request.user.role not in ['librarian', 'admin']:
            return redirect('book-list')
        return super().dispatch(request, *args, **kwargs)

# Borrow

class BorrowListView(LoginRequiredMixin, ListView):
    model = Borrow
    template_name = 'library/borrow_list.html'
    context_object_name = 'borrows'
    paginate_by = 15
    ordering = ['-borrow_date']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter by status
        status = self.request.GET.get('status', 'active')
        if status == 'active':
            queryset = queryset.filter(returned=False)
        elif status == 'returned':
            queryset = queryset.filter(returned=True)
        elif status == 'overdue':
            queryset = queryset.filter(returned=False, overdue=True)
        
        # Search by user or book
        search_query = self.request.GET.get('q')
        if search_query:
            queryset = queryset.filter(
                models.Q(user__username__icontains=search_query) |
                models.Q(book__title__icontains=search_query) |
                models.Q(user__first_name__icontains=search_query) |
                models.Q(user__last_name__icontains=search_query)
            )
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['borrows_active'] = True
        context['current_status'] = self.request.GET.get('status', 'active')

        
        today = date.today()
        
        for borrow in context['borrows']:
            if not borrow.returned:
                delta = borrow.due_date - today
                if delta.days > 0:
                    borrow.days_display = f"{delta.days} days left"
                elif delta.days == 0:
                    borrow.days_display = "Due today"
                else:
                    borrow.days_display = f"{abs(delta.days)} days overdue"
            else:
                borrow.days_display = "Returned"
        
        return context
    
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated or request.user.role not in ['librarian', 'admin']:
            return redirect('book-list')
        return super().dispatch(request, *args, **kwargs)
    
class BorrowReturnView(LoginRequiredMixin, UpdateView):
    model = Borrow
    fields = []  # No fields needed, just update status
    template_name = 'library/borrow_return.html'
    
    def form_valid(self, form):
        borrow = form.save(commit=False)
        borrow.returned = True
        borrow.return_date = date.today()
        borrow.save()
        
        # Update book availability
        book = borrow.book
        book.available_copies += 1
        if book.available_copies > 0:
            book.available = True
        book.save()
        
        return redirect('borrow-list')
    
    def get_success_url(self):
        return reverse_lazy('borrow-list')
    
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated or request.user.role not in ['librarian', 'admin']:
            return redirect('book-list')
        return super().dispatch(request, *args, **kwargs)
    

class BorrowCreateView(LoginRequiredMixin, CreateView):
    model = Borrow
    form_class = BorrowCreateForm
    template_name = 'library/borrow_form.html'
    success_url = reverse_lazy('borrow-list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['borrows_active'] = True
        return context
    
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated or request.user.role not in ['librarian', 'admin']:
            return redirect('book-list')
        return super().dispatch(request, *args, **kwargs)
    
    def form_valid(self, form):
        borrow = form.save(commit=False)
        
        # Update book availability
        book = borrow.book
        if book.available_copies > 0:
            book.available_copies -= 1
            if book.available_copies == 0:
                book.available = False
            book.save()
            
            return super().form_valid(form)
        else:
            return self.form_invalid(form)
        

class BorrowDetailView(LoginRequiredMixin, DetailView):
    model = Borrow
    template_name = 'library/borrow_detail.html'
    context_object_name = 'borrow'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['borrows_active'] = True
        
        today = date.today()
        if not self.object.returned:
            delta = self.object.due_date - today
            context['days_left'] = delta.days
            context['days_overdue'] = abs(delta.days) if delta.days < 0 else 0
        
        return context
class ExtendBorrowView(View):    
    def post(self, request, pk):
            borrow = get_object_or_404(Borrow, pk=pk)
            days = int(request.POST.get('days', '7'))
            
            borrow.due_date += timedelta(days=days)
            
            if borrow.due_date >= date.today():
                borrow.overdue = False
            else:
                borrow.overdue = True
            
            if not borrow.notes:
                borrow.notes = ""
            borrow.notes += f"\n[Extended on {date.today()}] +{days} days"
            
            borrow.save()
            
            return redirect('borrow-detail', pk=pk)

class QuickReturnView(View):

    def post(self, request, pk):
        borrow = get_object_or_404(Borrow, pk=pk)
        
        if not borrow.returned:
            borrow.returned = True
            borrow.return_date = date.today()
            
            book = borrow.book
            book.available_copies += 1
            if book.available_copies > 0:
                book.available = True
            book.save()
            
            borrow.save()
        
        return redirect('borrow-list')

class QuickExtendView(View):
    def post(self, request, pk):
        borrow = get_object_or_404(Borrow, pk=pk)
        days = 7  
        
        borrow.due_date += timedelta(days=days)
        borrow.overdue = False
        borrow.save()
        
        return redirect('borrow-list')
# MAnaging user 

class UserListView(LoginRequiredMixin, ListView):
    model = CustomUser
    template_name = 'library/user_list.html'
    context_object_name = 'users'
    
    def dispatch(self, request, *args, **kwargs):
        
        if not request.user.is_authenticated or request.user.role not in ['librarian', 'admin']:
            return redirect('book-list')
        return super().dispatch(request, *args, **kwargs)
    
class ChangeUserRoleView(View):
    def post(self, request, pk):
        user = get_object_or_404(CustomUser, pk=pk)
        new_role = request.POST.get('role')
        
        if new_role in ['member', 'librarian', 'admin']:
            user.role = new_role
            user.save()
        
        return redirect('user-list')
    
class UserBorrowsView(LoginRequiredMixin, ListView):
    template_name = 'library/user_borrows.html'
    context_object_name = 'borrows'
    
    def get_queryset(self):
        user_id = self.kwargs['pk']
        return Borrow.objects.filter(user_id=user_id).order_by('-borrow_date')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user'] = get_object_or_404(CustomUser, pk=self.kwargs['pk'])
        return context
    

# User profile

class UserProfileView(LoginRequiredMixin, TemplateView):
    template_name = 'library/user_profile.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        context.update({
            'current_borrows': Borrow.objects.filter(user=user, returned=False),
            'borrow_history': Borrow.objects.filter(user=user, returned=True)[:10],
        })
        return context


class UserProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = CustomUser
    template_name = 'library/user_profile_edit.html'
    fields = ['first_name', 'last_name', 'email', 'phone', 'address']
    success_url = reverse_lazy('user-profile')
    
    def get_object(self):
        return self.request.user
    

# user auth
class UserRegistrationView(SuccessMessageMixin, CreateView):
    model = CustomUser
    form_class = UserRegistrationForm
    template_name = 'library/register.html'
    success_url = reverse_lazy('login')
    success_message = "Account created successfully! Please log in."


class UserLoginView(SuccessMessageMixin, LoginView):
    template_name = 'library/login.html'
    success_message = "Welcome back!"
    redirect_authenticated_user = True
    
    def get_success_url(self):
        user = self.request.user
        
        if user.role in ['librarian', 'admin']:
            return reverse_lazy('manager-dashboard')
        else:
            return reverse_lazy('user-profile') 



class UserLogoutView(LogoutView):
    next_page = reverse_lazy('book-list')
