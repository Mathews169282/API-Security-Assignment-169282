"""
Incremental template testing to identify the exact cause of the TemplateSyntaxError.
"""
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')
import django
django.setup()

from django.test import TestCase, RequestFactory
from django.template import Template, Context
from django.contrib.auth import get_user_model
from django.urls import reverse

class IncrementalTemplateTest(TestCase):
    """Test templates incrementally to find the exact error."""
    
    @classmethod
    def setUpTestData(cls):
        """Set up test data for all test methods."""
        User = get_user_model()
        cls.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        from mainapp.models import Post, Comment
        cls.post = Post.objects.create(
            title='Test Post',
            content='This is a test post.',
            author=cls.user,
            is_published=True
        )
        
        cls.comment = Comment.objects.create(
            post=cls.post,
            author=cls.user,
            content='This is a test comment.'
        )
        
        # Create a request with user
        factory = RequestFactory()
        cls.request = factory.get(reverse('post-detail', kwargs={'pk': cls.post.pk}))
        cls.request.user = cls.user
        
        # Create a comment form
        from mainapp.forms import CommentForm
        cls.comment_form = CommentForm()
    
    def render_template(self, template_string, context=None):
        """Helper method to render a template string with context."""
        if context is None:
            context = {}
        context['request'] = self.request
        template = Template(template_string)
        return template.render(Context(context))
    
    def test_base_template(self):
        """Test that the base template extends correctly."""
        template = """
        {% extends 'base.html' %}
        {% block content %}
            <h1>Test Content</h1>
        {% endblock %}
        """
        rendered = self.render_template(template)
        self.assertIn('<h1>Test Content</h1>', rendered)
        print("✓ Base template extends correctly")
    
    def test_post_detail_basic(self):
        """Test basic post detail rendering."""
        template = """
        {% extends 'base.html' %}
        {% block content %}
            <h1>{{ post.title }}</h1>
            <p>{{ post.content }}</p>
            <p>By {{ post.author.username }}</p>
        {% endblock %}
        """
        context = {
            'post': self.post,
        }
        rendered = self.render_template(template, context)
        self.assertIn(self.post.title, rendered)
        self.assertIn(self.post.content, rendered)
        self.assertIn(self.post.author.username, rendered)
        print("✓ Basic post detail renders correctly")
    
    def test_comment_form(self):
        """Test the comment form rendering."""
        template = """
        {% extends 'base.html' %}
        {% load crispy_forms_tags %}
        {% block content %}
            {% if user.is_authenticated %}
                <form method="post">
                    {% csrf_token %}
                    {{ comment_form|crispy }}
                    <button type="submit">Submit</button>
                </form>
            {% else %}
                <p>Please login to comment.</p>
            {% endif %}
        {% endblock %}
        """
        context = {
            'post': self.post,
            'user': self.user,
            'comment_form': self.comment_form,
        }
        rendered = self.render_template(template, context)
        self.assertIn('name="content"', rendered)
        self.assertIn('Submit', rendered)
        print("✓ Comment form renders correctly")
    
    def test_comments_display(self):
        """Test the comments display."""
        template = """
        {% extends 'base.html' %}
        {% block content %}
            <h2>Comments</h2>
            {% if post.comments.exists %}
                {% for comment in post.comments.all %}
                    <div>
                        <p><strong>{{ comment.author.username }}</strong>: {{ comment.content }}</p>
                    </div>
                {% endfor %}
            {% else %}
                <p>No comments yet.</p>
            {% endif %}
        {% endblock %}
        """
        context = {
            'post': self.post,
        }
        rendered = self.render_template(template, context)
        self.assertIn(self.comment.content, rendered)
        print("✓ Comments display correctly")
    
    def test_full_post_detail(self):
        """Test the full post detail template."""
        # First, test with our simplified template
        from django.template.loader import render_to_string
        
        context = {
            'post': self.post,
            'user': self.user,
            'comment_form': self.comment_form,
            'object': self.post,  # Some views use 'object' instead of 'post'
        }
        
        # Render the test template
        rendered = render_to_string('mainapp/test_template.html', context, request=self.request)
        self.assertIn(self.post.title, rendered)
        self.assertIn(self.comment.content, rendered)
        print("✓ Simplified test template renders correctly")
        
        # Now try the original template
        try:
            rendered = render_to_string('mainapp/post_detail.html', context, request=self.request)
            self.assertIn(self.post.title, rendered)
            print("✓ Original post_detail.html renders correctly")
        except Exception as e:
            print(f"Error rendering original template: {str(e)}")
            raise
