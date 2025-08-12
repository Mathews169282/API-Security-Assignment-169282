import os
import django
from django.test import RequestFactory
from django.contrib.auth import get_user_model
from django.core.management import call_command

def test_add_comment():
    """Test the add_comment view directly."""
    # Set up Django
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')
    django.setup()
    
    # Import models and views after Django setup
    from mainapp.models import Post, Comment
    from mainapp.views import add_comment
    
    # Clean up any existing test data
    User = get_user_model()
    User.objects.filter(username='testuser').delete()
    
    # Create a test user
    user = User.objects.create_user('testuser', 'test@example.com', 'testpass123')
    
    # Create a test post
    post = Post.objects.create(
        title='Test Post',
        content='This is a test post.',
        author=user,
        is_published=True
    )
    
    # Create a request with required middleware
    from django.contrib.messages.middleware import MessageMiddleware
    from django.contrib.sessions.middleware import SessionMiddleware
    
    factory = RequestFactory()
    request = factory.post(f'/post/{post.pk}/comment/', {'content': 'A test comment'})
    request.user = user
    
    # Add session and message middleware
    middleware = SessionMiddleware(lambda req: None)
    middleware.process_request(request)
    request.session.save()
    
    middleware = MessageMiddleware(lambda req: None)
    middleware.process_request(request)
    
    # Call the view
    from django.shortcuts import redirect
    response = add_comment(request, pk=post.pk)
    
    # Check if the comment was created
    comment_exists = Comment.objects.filter(
        post=post, 
        author=user, 
        content='A test comment'
    ).exists()
    
    print(f"Comment created: {comment_exists}")
    print(f"Response status code: {response.status_code}")
    print(f"Redirect URL: {getattr(response, 'url', 'N/A')}")
    
    return comment_exists and response.status_code == 302

if __name__ == '__main__':
    result = test_add_comment()
    print(f"\nTest {'PASSED' if result else 'FAILED'}")
