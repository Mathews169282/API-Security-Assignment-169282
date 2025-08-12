import sys
import io
from io import StringIO
from unittest import TestLoader, TextTestRunner
from django.test.runner import DiscoverRunner

# Redirect stdout and stderr to capture all output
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
    
    # Write to files
    with open('test_output.txt', 'w', encoding='utf-8') as f:
        f.write("=== STDOUT ===\n")
        f.write(output)
        f.write("\n\n=== STDERR ===\n")
        f.write(errors)
    
    print(f"Test output written to test_output.txt")
    print(f"Exit code: {1 if failures else 0}")
    
finally:
    # Restore stdout and stderr
    sys.stdout = original_stdout
    sys.stderr = original_stderr
