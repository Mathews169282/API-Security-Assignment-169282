"""
A simplified test case to help identify the template syntax error.
"""
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')
import django
django.setup()

from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from mainapp.models import Post, Comment

class SimpleCommentTest(TestCase):
    """A simplified test case for comment functionality."""
    
    def setUp(self):
        """Set up test data."""
        self.user = get_user_model().objects.create_user(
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
        self.client.login(username='testuser', password='testpass123')
    
    def test_simple_comment_creation(self):
        """Test creating a simple comment."""
        # Create a comment directly
        comment = Comment.objects.create(
            post=self.post,
            author=self.user,
            content='A test comment.'
        )
        self.assertEqual(comment.content, 'A test comment.')
    
    def test_simple_post_detail_view(self):
        """Test accessing the post detail view directly."""
        response = self.client.get(reverse('post-detail', kwargs={'pk': self.post.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'mainapp/post_detail.html')
    
    def test_simple_comment_submission(self):
        """Test submitting a comment through the view."""
        response = self.client.post(
            reverse('add-comment', kwargs={'pk': self.post.pk}),
            {'content': 'A test comment.'},
            follow=True
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Comment.objects.filter(content='A test comment.').exists())
