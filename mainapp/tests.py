import os
import tempfile
from datetime import date

from django.test import TestCase, Client, override_settings
from django.contrib.auth import get_user_model
from django.urls import reverse

from .models import Profile, Post, Comment
from .forms import UserRegisterForm, ProfileUpdateForm, PostForm, CommentForm

# Get the User model
User = get_user_model()

# Create a temporary directory for media files during tests
MEDIA_ROOT = tempfile.mkdtemp()

@override_settings(MEDIA_ROOT=MEDIA_ROOT)
class UserModelTest(TestCase):
    """Test cases for the User model and related functionality."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_user_creation(self):
        """Test user creation and string representation."""
        self.assertEqual(str(self.user), 'testuser')
    
    def test_profile_creation(self):
        """Test that a profile is automatically created for a new user."""
        self.assertTrue(hasattr(self.user, 'profile'))
        self.assertEqual(str(self.user.profile), "testuser's Profile")
    
    def test_profile_update(self):
        """Test updating a user's profile."""
        self.user.profile.bio = 'Test bio'
        self.user.profile.location = 'Test Location'
        self.user.profile.birth_date = date(1990, 1, 1)
        self.user.profile.save()
        
        updated_profile = Profile.objects.get(user=self.user)
        self.assertEqual(updated_profile.bio, 'Test bio')
        self.assertEqual(updated_profile.location, 'Test Location')
        self.assertEqual(updated_profile.birth_date, date(1990, 1, 1))


@override_settings(MEDIA_ROOT=MEDIA_ROOT)
class PostModelTest(TestCase):
    """Test cases for the Post model and related functionality."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        self.post = Post.objects.create(
            title='Test Post',
            content='This is a test post.',
            author=self.user,
            is_published=True
        )
    
    def test_post_creation(self):
        """Test post creation and string representation."""
        self.assertEqual(str(self.post), 'Test Post')
        self.assertEqual(self.post.slug, 'test-post')
        self.assertTrue(self.post.is_published)
        self.assertIsNotNone(self.post.published_date)
    
    def test_post_unpublished(self):
        """Test creating an unpublished post."""
        post = Post.objects.create(
            title='Draft Post',
            content='This is a draft post.',
            author=self.user,
            is_published=False
        )
        self.assertFalse(post.is_published)
        self.assertIsNone(post.published_date)
    
    def test_get_absolute_url(self):
        """Test the get_absolute_url method."""
        expected_url = f'/post/{self.post.pk}/'  # Using pk instead of id for consistency
        self.assertEqual(self.post.get_absolute_url(), expected_url)


@override_settings(MEDIA_ROOT=MEDIA_ROOT)
class CommentModelTest(TestCase):
    """Test cases for the Comment model and related functionality."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        self.post = Post.objects.create(
            title='Test Post',
            content='This is a test post.',
            author=self.user,
            is_published=True
        )
        
        self.comment = Comment.objects.create(
            post=self.post,
            author=self.user,
            content='This is a test comment.'
        )
    
    def test_comment_creation(self):
        """Test comment creation and string representation."""
        self.assertEqual(str(self.comment), 'Comment by testuser on Test Post')
        self.assertTrue(self.comment.is_approved)
    
    def test_comment_approval(self):
        """Test comment approval functionality."""
        comment = Comment.objects.create(
            post=self.post,
            author=self.user,
            content='This comment needs approval.',
            is_approved=False
        )
        self.assertFalse(comment.is_approved)
        
        comment.is_approved = True
        comment.save()
        self.assertTrue(comment.is_approved)


class UserRegistrationTest(TestCase):
    """Test user registration and authentication."""
    
    def test_user_registration_view(self):
        """Test the user registration view."""
        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'mainapp/register.html')
        self.assertContains(response, 'Register')
    
    def test_user_registration_form(self):
        """Test the user registration form with valid data."""
        form_data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password1': 'testpass123',
            'password2': 'testpass123',
        }
        form = UserRegisterForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_user_registration(self):
        """Test user registration and redirection."""
        response = self.client.post(
            reverse('register'),
            {
                'username': 'newuser',
                'email': 'newuser@example.com',
                'password1': 'testpass123',
                'password2': 'testpass123',
            },
            follow=True
        )
        self.assertEqual(response.status_code, 200)
        self.assertRedirects(response, reverse('profile'))
        self.assertTrue(User.objects.filter(username='newuser').exists())


class PostViewsTest(TestCase):
    """Test post-related views."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        self.post = Post.objects.create(
            title='Test Post',
            content='This is a test post.',
            author=self.user,
            is_published=True
        )
        
        self.client = Client()
    
    def test_post_list_view(self):
        """Test the post list view."""
        response = self.client.get(reverse('post-list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'mainapp/post_list.html')
        self.assertContains(response, 'Test Post')
    
    def test_post_detail_view(self):
        """Test the post detail view."""
        response = self.client.get(self.post.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'mainapp/post_detail.html')
        self.assertContains(response, 'Test Post')
    
    def test_post_create_view_authenticated(self):
        """Test post creation by an authenticated user."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.post(
            reverse('post-create'),
            {
                'title': 'New Test Post',
                'content': 'This is a new test post.',
                'is_published': True
            }
        )
        self.assertEqual(response.status_code, 302)  # Should redirect
        self.assertEqual(Post.objects.count(), 2)
        self.assertTrue(Post.objects.filter(title='New Test Post').exists())
    
    def test_post_create_view_unauthenticated(self):
        """Test that unauthenticated users are redirected to login."""
        response = self.client.get(reverse('post-create'))
        self.assertEqual(response.status_code, 302)  # Should redirect to login
        self.assertRedirects(
            response, 
            f"{reverse('login')}?next={reverse('post-create')}"
        )


class CommentViewsTest(TestCase):
    """Test comment-related views."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        self.post = Post.objects.create(
            title='Test Post',
            content='This is a test post.',
            author=self.user,
            is_published=True
        )
        
        self.comment = Comment.objects.create(
            post=self.post,
            author=self.user,
            content='This is a test comment.'
        )
        
        self.client = Client()
        self.client.login(username='testuser', password='testpass123')
    
    def test_add_comment_authenticated(self):
        """Test adding a comment by an authenticated user."""
        print("\n=== Starting test_add_comment_authenticated ===")
        
        # Get initial comment count
        initial_count = Comment.objects.count()
        print(f"Initial comment count: {initial_count}")
        
        # Prepare the request data
        url = reverse('add-comment', kwargs={'pk': self.post.pk})
        data = {'content': 'Another test comment.'}
        print(f"POST URL: {url}")
        print(f"POST data: {data}")
        
        # Make the request
        print("Making POST request...")
        response = self.client.post(url, data, follow=True)
        
        # Print response details
        print(f"Response status code: {response.status_code}")
        print(f"Redirect chain: {getattr(response, 'redirect_chain', 'N/A')}")
        print(f"Final URL: {response.request['PATH_INFO'] if hasattr(response, 'request') else 'N/A'}")
        
        # Check the final comment count
        final_count = Comment.objects.count()
        print(f"Final comment count: {final_count}")
        
        # Check if the new comment exists
        comment_exists = Comment.objects.filter(
            post=self.post,
            author=self.user,
            content='Another test comment.'
        ).exists()
        print(f"New comment exists in database: {comment_exists}")
        
        # Print all comments for this post
        print("\nAll comments for this post:")
        for i, comment in enumerate(Comment.objects.filter(post=self.post), 1):
            print(f"{i}. {comment.content} (ID: {comment.id}, Author: {comment.author.username})")
        
        # Run assertions
        print("\nRunning assertions...")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(final_count, initial_count + 1)
        self.assertTrue(comment_exists)
        
        print("=== Test completed ===\n")
    
    def test_add_comment_unauthenticated(self):
        """Test that unauthenticated users cannot add comments."""
        self.client.logout()
        response = self.client.post(
            reverse('add-comment', kwargs={'pk': self.post.pk}),
            {'content': 'Unauthenticated comment.'},
            follow=True
        )
        # Only the one from setUp should exist
        self.assertEqual(Comment.objects.count(), 1)  
        self.assertRedirects(
            response, 
            f"{reverse('login')}?next={reverse('add-comment', kwargs={'pk': self.post.pk})}"
        )


class FormTests(TestCase):
    """Test forms for validation and functionality."""
    
    def test_user_register_form_valid(self):
        """Test the user registration form with valid data."""
        form_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password1': 'testpass123',
            'password2': 'testpass123',
        }
        form = UserRegisterForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_user_register_form_invalid(self):
        """Test the user registration form with invalid data."""
        form_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password1': 'testpass123',
            'password2': 'differentpass',
        }
        form = UserRegisterForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('password2', form.errors)
    
    def test_post_form_valid(self):
        """Test the post form with valid data."""
        form_data = {
            'title': 'Test Post',
            'content': 'This is a test post.',
            'is_published': True,
        }
        form = PostForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_post_form_invalid(self):
        """Test the post form with missing required fields."""
        form_data = {
            'title': '',  # Title is required
            'content': 'This is a test post.',
            'is_published': True,
        }
        form = PostForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('title', form.errors)

    def test_comment_form_valid(self):
        """Test the comment form with valid data."""
        form_data = {
            'content': 'This is a test comment.',
        }
        form = CommentForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_comment_form_invalid(self):
        """Test the comment form with empty content."""
        form_data = {
            'content': '',  # Content is required
        }
        form = CommentForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('content', form.errors)


class ProfileUpdateTest(TestCase):
    """Test profile update functionality."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client = Client()
        self.client.login(username='testuser', password='testpass123')
    
    def test_profile_update_view(self):
        """Test the profile update view."""
        response = self.client.get(reverse('profile'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'mainapp/profile.html')
    
    def test_profile_update_form_valid(self):
        """Test the profile update form with valid data."""
        form_data = {
            'bio': 'This is a test bio.',
            'location': 'Test Location',
            'birth_date': '1990-01-01',
        }
        form = ProfileUpdateForm(data=form_data, instance=self.user.profile)
        self.assertTrue(form.is_valid())
    
    def test_profile_update(self):
        """Test updating a user's profile."""
        response = self.client.post(
            reverse('profile'),
            {
                'bio': 'Updated bio',
                'location': 'Updated Location',
                'birth_date': '1990-01-01',
            },
            follow=True
        )
        
        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertEqual(self.user.profile.bio, 'Updated bio')
        self.assertEqual(self.user.profile.location, 'Updated Location')
        self.assertEqual(str(self.user.profile.birth_date), '1990-01-01')
