import os
import django
from django.test import RequestFactory
from django.contrib.auth import get_user_model
from django.core.management import call_command

def test_comment_flow():
    """Test the comment flow directly."""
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
    print("Creating test user...")
    user = User.objects.create_user('testuser', 'test@example.com', 'testpass123')
    print(f"Created user: {user}")
    
    # Create a test post
    print("Creating test post...")
    post = Post.objects.create(
        title='Test Post',
        content='This is a test post.',
        author=user,
        is_published=True
    )
    print(f"Created post: {post}")
    
    # Create a test comment
    print("Creating test comment...")
    comment = Comment.objects.create(
        post=post,
        author=user,
        content='This is a test comment.'
    )
    print(f"Created comment: {comment}")
    
    # Set up the request
    print("\n=== Testing add_comment view ===")
    factory = RequestFactory()
    url = f'/post/{post.pk}/comment/'
    data = {'content': 'Another test comment.'}
    
    print(f"URL: {url}")
    print(f"Data: {data}")
    
    # Create a POST request
    request = factory.post(url, data)
    request.user = user
    
    # Add session
    from django.contrib.sessions.middleware import SessionMiddleware
    middleware = SessionMiddleware(lambda req: None)
    middleware.process_request(request)
    request.session.save()
    
    # Add messages
    from django.contrib.messages.middleware import MessageMiddleware
    from django.contrib.messages.storage.fallback import FallbackStorage
    middleware = MessageMiddleware(lambda req: None)
    middleware.process_request(request)
    
    # Call the view
    print("\nCalling add_comment view...")
    response = add_comment(request, pk=post.pk)
    
    # Print results
    print("\n=== Results ===")
    print(f"Response status code: {getattr(response, 'status_code', 'N/A')}")
    print(f"Redirect URL: {getattr(response, 'url', 'N/A')}")
    
    # Check if the comment was created
    new_comment = Comment.objects.filter(
        post=post,
        author=user,
        content='Another test comment.'
    ).first()
    
    if new_comment:
        print(f"New comment created with ID: {new_comment.id}")
    else:
        print("No new comment was created")
    
    # Print all comments
    print("\nAll comments:")
    for i, c in enumerate(Comment.objects.all(), 1):
        print(f"{i}. {c.content} (ID: {c.id}, Author: {c.author.username}, Post: {c.post.id})")
    
    # Check if the test passed
    if new_comment and response.status_code == 302:
        print("\n✅ Test passed!")
        return True
    else:
        print("\n❌ Test failed!")
        return False

if __name__ == "__main__":
    test_comment_flow()
