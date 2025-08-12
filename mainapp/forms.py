from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.contrib.auth import get_user_model
from .models import Profile, Post, Comment, Category, Tag

User = get_user_model()

class CustomUserCreationForm(UserCreationForm):
    """
    A form that creates a user, with no privileges, from the given email and
    password.
    """
    class Meta:
        model = User
        fields = ('username', 'email')


class CustomUserChangeForm(UserChangeForm):
    """A form for updating users. Includes all the fields on the user."""
    class Meta:
        model = User
        fields = ('username', 'email')


class ProfileUpdateForm(forms.ModelForm):
    """Form for updating user profile information with avatar support."""
    remove_avatar = forms.BooleanField(
        required=False,
        widget=forms.HiddenInput(),
        label='Remove avatar'
    )
    
    class Meta:
        model = Profile
        fields = ['bio', 'location', 'birth_date', 'profile_picture']
        widgets = {
            'birth_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'bio': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'profile_picture': forms.FileInput(attrs={
                'class': 'd-none',
                'accept': 'image/*',
                'onchange': 'previewImage(this)'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['profile_picture'].help_text = 'Recommended size: 200x200px. Max size: 2MB.'
    
    def clean_profile_picture(self):
        profile_picture = self.cleaned_data.get('profile_picture')
        
        # If no new file is uploaded, return the existing one
        if not profile_picture:
            return self.instance.profile_picture
            
        # Check file size (2MB max)
        if profile_picture.size > 2 * 1024 * 1024:
            raise forms.ValidationError('Image file too large (max 2MB)')
            
        # Check file type
        valid_types = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
        if profile_picture.content_type not in valid_types:
            raise forms.ValidationError('Only JPG, PNG, GIF, and WebP formats are supported.')
            
        return profile_picture


class PostForm(forms.ModelForm):
    """Form for creating and updating blog posts."""
    class Meta:
        model = Post
        fields = ['title', 'content', 'category', 'tags', 'is_published']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 6, 'class': 'form-control'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'tags': forms.SelectMultiple(attrs={'class': 'form-select', 'data-placeholder': 'Select tags...'}),
            'is_published': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make category field optional
        self.fields['category'].required = False
        # Optimize querysets
        self.fields['category'].queryset = Category.objects.all()
        self.fields['tags'].queryset = Tag.objects.all()
        # Add custom classes for better styling
        self.fields['tags'].help_text = 'Hold down "Control" or "Command" to select multiple tags.'


class CommentForm(forms.ModelForm):
    """Form for adding comments to blog posts."""
    class Meta:
        model = Comment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 3, 'class': 'form-control', 'placeholder': 'Add a comment...'}),
        }


class UserRegisterForm(UserCreationForm):
    """
    Form for user registration with email field.
    """
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']
        help_texts = {
            'username': 'Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only.',
        }


class SearchForm(forms.Form):
    """Form for searching blog posts."""
    query = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search posts...',
            'aria-label': 'Search',
        })
    )
    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        required=False,
        empty_label='All Categories',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    tags = forms.ModelMultipleChoiceField(
        queryset=Tag.objects.all(),
        required=False,
        widget=forms.SelectMultiple(attrs={
            'class': 'form-select',
            'data-placeholder': 'Any tag',
            'multiple': 'multiple'
        })
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Optimize querysets
        self.fields['category'].queryset = Category.objects.all().order_by('name')
        self.fields['tags'].queryset = Tag.objects.all().order_by('name')
