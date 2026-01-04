from django.urls import path
from .views import ( BookListView, UserLoginView, UserLogoutView,BookUpdateView,
                     UserRegistrationView, ManagerDashboardView,BookCreateView,
                     BookDeleteView, ManagerBookListView, BorrowListView,
                     BorrowReturnView, BorrowCreateView, BorrowDetailView,
                     ExtendBorrowView, QuickReturnView, QuickExtendView,
                     UserListView, ChangeUserRoleView, UserBorrowsView,
                     UserProfileUpdateView, UserProfileView
                    )

urlpatterns = [
    path('',BookListView.as_view(),name='book-list'),
    path('manager-dashboard/', ManagerDashboardView.as_view(), name='manager-dashboard'),
    path('book/add/', BookCreateView.as_view(), name='book-add'),
    path('book/<int:pk>/edit/', BookUpdateView.as_view(), name='book-edit'),
    path('book/<int:pk>/delete/', BookDeleteView.as_view(), name='book-delete'),
    path('manager/books/', ManagerBookListView.as_view(), name='book-list-manager'),

    path('manager/borrows/', BorrowListView.as_view(), name='borrow-list'),
    path('borrow/<int:pk>/return/', BorrowReturnView.as_view(), name='borrow-return'),
    path('borrow/new/', BorrowCreateView.as_view(), name='borrow-create'),
    path('borrow/<int:pk>/', BorrowDetailView.as_view(), name='borrow-detail'),
    path('borrow/<int:pk>/extend/', ExtendBorrowView.as_view(), name='extend-borrow'),    
    path('borrow/<int:pk>/quick-return/', QuickReturnView.as_view(), name='quick-return'),
    path('borrow/<int:pk>/quick-extend/', QuickExtendView.as_view(), name='quick-extend'),

    path('users/', UserListView.as_view(), name='user-list'),
    path('user/<int:pk>/change-role/', ChangeUserRoleView.as_view(), name='change-user-role'),
    path('user/<int:pk>/borrows/', UserBorrowsView.as_view(), name='user-borrows'),


    path('profile/', UserProfileView.as_view(), name='user-profile'),
    path('profile/edit/', UserProfileUpdateView.as_view(), name='user-profile-edit'),
    
    path('login/', UserLoginView.as_view(), name='login'),
    path('logout/', UserLogoutView.as_view(), name='logout'),
    path('register/', UserRegistrationView.as_view(), name='register'),

]
