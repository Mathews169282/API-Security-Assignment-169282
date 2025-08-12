import os
import sys
from io import StringIO
from django.test.runner import DiscoverRunner
from django.conf import settings

def run_tests():
    """Run tests and capture output."""
    # Redirect stdout and stderr to capture output
    original_stdout = sys.stdout
    original_stderr = sys.stderr
    sys.stdout = StringIO()
    sys.stderr = StringIO()
    
    try:
        # Run the specific test
        test_runner = DiscoverRunner(verbosity=2)
        failures = test_runner.run_tests(['mainapp.tests.CommentViewsTest.test_add_comment_authenticated'])
        
        # Get the output
        output = sys.stdout.getvalue()
        errors = sys.stderr.getvalue()
        
        # Print the output
        print("=== STDOUT ===")
        print(output)
        print("\n=== STDERR ===")
        print(errors)
        
        return failures == 0
    finally:
        # Restore stdout and stderr
        sys.stdout = original_stdout
        sys.stderr = original_stderr

if __name__ == "__main__":
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "myproject.settings")
    import django
    django.setup()
    
    success = run_tests()
    sys.exit(0 if success else 1)
