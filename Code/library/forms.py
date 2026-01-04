from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser, Book, Borrow

class BorrowCreateForm(forms.ModelForm):
    class Meta:
        model = Borrow
        fields = ['book', 'user', 'due_date', 'notes']
        widgets = {
            'due_date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['book'].queryset = Book.objects.filter(available=True)
      
        self.fields['user'].queryset = CustomUser.objects.filter(role='member')


class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    phone = forms.CharField(max_length=15, required=False)
    address = forms.CharField(widget=forms.Textarea, required=False)
    
    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'first_name', 'last_name', 
                 'phone', 'address', 'password1', 'password2']