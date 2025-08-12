from django.shortcuts import render, redirect, get_object_or_404
from django.db import models
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView
)
from django.contrib import messages
from django.urls import reverse_lazy
from django.utils import timezone
from django.db.models import Count, Q
from django.utils.decorators import method_decorator

from .models import Post, Comment, Profile
from .forms import (
    UserRegisterForm, ProfileUpdateForm, 
    PostForm, CommentForm, SearchForm
)

def home(request):
    """Render the home page with recent published posts."""
    posts = Post.objects.filter(is_published=True).order_by('-published_date')[:5]
    context = {
        'title': 'Home',
        'posts': posts,
    }
    return render(request, 'mainapp/home.html', context)

def register_view(request):
    """Handle user registration with extended user model."""
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Create user profile
            Profile.objects.create(user=user)
            # Log the user in
            login(request, user)
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}! You are now logged in.')
            return redirect('profile')
    else:
        form = UserRegisterForm()
    
    context = {
        'title': 'Register',
        'form': form,
    }
    return render(request, 'mainapp/register.html', context)

def login_view(request):
    """Handle user login."""
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {username}!')
                return redirect('home')
    else:
        form = AuthenticationForm()
    
    context = {
        'title': 'Login',
        'form': form,
    }
    return render(request, 'mainapp/login.html', context)

@login_required
def logout_view(request):
    """Handle user logout."""
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')

@login_required
def profile_view(request):
    """Display and update user profile with avatar handling."""
    profile = request.user.profile
    
    if request.method == 'POST':
        # Check if we need to remove the avatar
        if 'remove_avatar' in request.POST:
            if profile.profile_picture:
                # Delete the old file if it exists
                profile.profile_picture.delete(save=False)
                profile.profile_picture = None
                profile.save()
                messages.success(request, 'Profile picture removed successfully.')
                return redirect('profile')
        
        # Handle form submission with file upload
        form = ProfileUpdateForm(
            request.POST, 
            request.FILES, 
            instance=profile
        )
        
        if form.is_valid():
            # Check if a new file is being uploaded
            if 'profile_picture' in request.FILES:
                # Delete the old file if it exists
                if profile.profile_picture:
                    profile.profile_picture.delete(save=False)
                # Save the new file
                profile = form.save(commit=False)
                profile.profile_picture = request.FILES['profile_picture']
                profile.save()
                messages.success(request, 'Profile picture updated successfully!')
            else:
                form.save()
                messages.success(request, 'Your profile has been updated!')
            return redirect('profile')
    else:
        form = ProfileUpdateForm(instance=request.user.profile)
    
    context = {
        'title': 'My Profile',
        'form': form,
    }
    context = {
        'title': 'My Profile',
        'form': form,
        'active_tab': 'profile'
    }
    return render(request, 'mainapp/profile.html', context)


class DashboardView(LoginRequiredMixin, TemplateView):
    """User dashboard view with activity summary and quick actions."""
    template_name = 'mainapp/dashboard.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # User's recent posts
        recent_posts = Post.objects.filter(author=user).order_by('-created_at')[:5]
        
        # User's recent comments
        recent_comments = Comment.objects.filter(author=user).select_related('post').order_by('-created_at')[:5]
        
        # User statistics
        post_count = Post.objects.filter(author=user).count()
        comment_count = Comment.objects.filter(author=user).count()
        
        # Latest activity (combine posts and comments)
        latest_activity = list(Post.objects.filter(author=user)) + list(Comment.objects.filter(author=user))
        latest_activity.sort(key=lambda x: x.created_at, reverse=True)
        latest_activity = latest_activity[:5]
        
        context.update({
            'title': 'Dashboard',
            'active_tab': 'dashboard',
            'recent_posts': recent_posts,
            'recent_comments': recent_comments,
            'post_count': post_count,
            'comment_count': comment_count,
            'latest_activity': latest_activity,
        })
        
        return context


# Blog Post Views
class PostListView(ListView):
    """Display a list of published blog posts."""
    model = Post
    template_name = 'mainapp/post_list.html'
    context_object_name = 'posts'
    paginate_by = 5
    
    def get_queryset(self):
        return Post.objects.filter(
            is_published=True
        ).order_by('-published_date')


class UserPostListView(ListView):
    """Display a list of posts by a specific user."""
    model = Post
    template_name = 'mainapp/user_posts.html'
    context_object_name = 'posts'
    paginate_by = 5
    
    def get_queryset(self):
        user = get_object_or_404(User, username=self.kwargs.get('username'))
        return Post.objects.filter(
            author=user,
            is_published=True
        ).order_by('-published_date')


class PostDetailView(DetailView):
    """Display a single blog post with comments."""
    model = Post
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comment_form'] = CommentForm()
        return context


class PostCreateView(LoginRequiredMixin, CreateView):
    """Create a new blog post."""
    model = Post
    form_class = PostForm
    
    def form_valid(self, form):
        form.instance.author = self.request.user
        if form.instance.is_published and not form.instance.published_date:
            form.instance.published_date = timezone.now()
        messages.success(self.request, 'Post created successfully!')
        return super().form_valid(form)


class PostUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """Update an existing blog post."""
    model = Post
    form_class = PostForm
    
    def form_valid(self, form):
        if form.instance.is_published and not form.instance.published_date:
            form.instance.published_date = timezone.now()
        messages.success(self.request, 'Post updated successfully!')
        return super().form_valid(form)
    
    def test_func(self):
        post = self.get_object()
        return self.request.user == post.author


class PostDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """Delete a blog post."""
    model = Post
    success_url = '/'
    
    def test_func(self):
        post = self.get_object()
        return self.request.user == post.author
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Post deleted successfully!')
        return super().delete(request, *args, **kwargs)


@login_required
def add_comment(request, pk):
    """Add a comment to a blog post."""
    post = get_object_or_404(Post, pk=pk)
    
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.save()
            messages.success(request, 'Your comment has been added and is awaiting approval!')
            return redirect('post-detail', pk=post.pk)
        else:
            # If form is invalid, show the errors
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
            # Store the form data in the session to repopulate the form
            request.session['comment_form_data'] = request.POST
    
    # For GET requests or invalid POSTs, redirect back to the post detail page
    # with the fragment identifier for the comment form
    return redirect(f"{reverse('post-detail', kwargs={'pk': post.pk})}#comment-form")

def search_posts(request):
    """
    View for searching blog posts with filters.
    """
    form = SearchForm(request.GET or None)
    posts = Post.objects.filter(is_published=True).order_by('-published_date')
    
    if form.is_valid():
        query = form.cleaned_data.get('query')
        category = form.cleaned_data.get('category')
        tags = form.cleaned_data.get('tags')
        
        if query:
            posts = posts.filter(
                models.Q(title__icontains=query) | 
                models.Q(content__icontains=query) |
                models.Q(author__username__icontains=query)
            )
        
        if category:
            posts = posts.filter(category=category)
            
        if tags:
            # Filter posts that have any of the selected tags
            posts = posts.filter(tags__in=tags).distinct()
    
    context = {
        'title': 'Search Results',
        'form': form,
        'posts': posts,
        'search_performed': bool(request.GET)
    }
    return render(request, 'mainapp/post_search.html', context)
