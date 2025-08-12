"""
The simplest possible test case to identify the template syntax error.
"""
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')
import django
django.setup()

from django.test import TestCase, RequestFactory
from django.template import Template, Context
from django.contrib.auth import get_user_model

class SimplestTest(TestCase):
    """The simplest possible template rendering test."""
    
    def test_simplest_template(self):
        """Test rendering a very simple template."""
        print("\nTesting simplest template...")
        
        # Create a simple template string
        template_string = """
        <!DOCTYPE html>
        <html>
        <head><title>Test</title></head>
        <body>
            <h1>Hello, {{ name }}!</h1>
        </body>
        </html>
        """
        
        # Create a simple context
        context = Context({'name': 'World'})
        
        # Create and render the template
        template = Template(template_string)
        rendered = template.render(context)
        
        # Check if the rendering was successful
        self.assertIn('Hello, World!', rendered)
        print("Simplest template rendered successfully!")
    
    def test_simplest_include(self):
        """Test including the test template."""
        print("\nTesting simplest include...")
        
        # Create a simple template that includes our test template
        template_string = """
        {% extends 'base.html' %}
        {% block content %}
            <h1>Test Include</h1>
            {% include 'mainapp/test_template.html' %}
        {% endblock %}
        """
        
        # Create a user and post for the context
        User = get_user_model()
        user = User.objects.create_user(username='testuser', email='test@example.com')
        from mainapp.models import Post
        post = Post.objects.create(
            title='Test Post',
            content='Test Content',
            author=user,
            is_published=True
        )
        
        # Create a request
        factory = RequestFactory()
        request = factory.get('/')
        request.user = user
        
        # Create context with the required variables
        from mainapp.forms import CommentForm
        context = {
            'post': post,
            'user': user,
            'comment_form': CommentForm(),
            'request': request,
        }
        
        # Create and render the template
        try:
            template = Template(template_string)
            context = Context(context)
            rendered = template.render(context)
            print("Template with include rendered successfully!")
            self.assertTrue(True)
        except Exception as e:
            print(f"Template rendering failed with error: {str(e)}")
            raise
