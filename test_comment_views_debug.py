import os
import sys
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from mainapp.models import Post, Comment

class CommentViewsDebugTest(TestCase):
    """Debug test for comment views with detailed output."""
    
    def setUp(self):
        """Set up test data with debug output."""
        print("\n=== Setting up test data ===")
        self.User = get_user_model()
        
        # Clean up any existing test users
        self.User.objects.filter(username='testuser').delete()
        
        # Create a test user
        print("Creating test user...")
        self.user = self.User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        print(f"Created user: {self.user}")
        
        # Create a test post
        print("Creating test post...")
        self.post = Post.objects.create(
            title='Test Post',
            content='This is a test post.',
            author=self.user,
            is_published=True
        )
        print(f"Created post: {self.post}")
        
        # Create a test comment
        print("Creating test comment...")
        self.comment = Comment.objects.create(
            post=self.post,
            author=self.user,
            content='This is a test comment.'
        )
        print(f"Created comment: {self.comment}")
        
        # Set up the client and log in
        print("Setting up test client and logging in...")
        self.client = Client()
        self.client.login(username='testuser', password='testpass123')
        print("=== Setup complete ===\n")
    
    def test_add_comment_authenticated_debug(self):
        """Debug test for adding a comment by an authenticated user."""
        print("\n=== Running test_add_comment_authenticated_debug ===")
        
        # Print initial comment count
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
        print(f"Redirect chain: {response.redirect_chain}")
        print(f"Final URL: {response.request['PATH_INFO'] if hasattr(response, 'request') else 'N/A'}")
        
        # Check if the comment was created
        final_count = Comment.objects.count()
        print(f"Final comment count: {final_count}")
        print(f"Comment created: {final_count > initial_count}")
        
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
        
        # Assertions
        print("\nRunning assertions...")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(final_count, initial_count + 1)
        self.assertTrue(comment_exists)
        
        print("=== Test completed successfully ===\n")

if __name__ == '__main__':
    import django
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')
    django.setup()
    
    # Run the test directly
    test = CommentViewsDebugTest()
    test.setUp()
    test.test_add_comment_authenticated_debug()
