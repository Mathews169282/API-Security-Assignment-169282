"""
Minimal test case to help identify the template syntax error.
"""
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')
import django
django.setup()

from django.test import TestCase, Client, RequestFactory
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.contrib.messages import get_messages

from mainapp.models import Post
from mainapp.views import PostDetailView

class MinimalTest(TestCase):
    """Minimal test case for debugging template issues."""
    
    def setUp(self):
        """Set up test data."""
        self.factory = RequestFactory()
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
    
    def test_post_detail_view_get(self):
        """Test that the post detail view renders correctly with a simplified template."""
        print("\nTesting post detail view with simplified template...")
        try:
            from django.template.loader import render_to_string
            from django.template import RequestContext
            from mainapp.forms import CommentForm
            
            request = self.factory.get(reverse('post-detail', kwargs={'pk': self.post.pk}))
            request.user = self.user
            
            # Create a comment form
            comment_form = CommentForm()
            
            # Minimal context
            context = {
                'post': self.post,
                'user': self.user,
                'comment_form': comment_form,
                'request': request,
            }
            
            # Try rendering the simplified template
            try:
                rendered = render_to_string('mainapp/test_template.html', context, request=request)
                print("Simplified template rendered successfully!")
                self.assertTrue(True)
            except Exception as e:
                print(f"Simplified template rendering failed with error: {str(e)}")
                raise
                
            # Now try the original template
            print("\nTesting original post_detail template...")
            try:
                rendered = render_to_string('mainapp/post_detail.html', context, request=request)
                print("Original template rendered successfully!")
                self.assertTrue(True)
            except Exception as e:
                print(f"Original template rendering failed with error: {str(e)}")
                raise
                
        except Exception as e:
            print(f"Test failed with error: {str(e)}")
            raise
    
    def test_comment_form_in_context(self):
        """Test that the comment form is in the context."""
        print("\nTesting comment form in context...")
        try:
            # Get the view
            request = self.factory.get(reverse('post-detail', kwargs={'pk': self.post.pk}))
            request.user = self.user
            
            # Get the view response
            response = PostDetailView.as_view()(request, pk=self.post.pk)
            
            # Check if the form is in the context
            self.assertIn('comment_form', response.context_data, "Comment form not in context")
            print("Comment form found in context!")
            
        except Exception as e:
            print(f"Test failed with error: {str(e)}")
            raise
