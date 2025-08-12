import os
import sys
import django
from django.test.utils import setup_test_environment
from django.conf import settings

def run_tests():
    # Set up Django environment
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')
    django.setup()
    
    # Set up test environment
    setup_test_environment()
    
    # Import test cases
    from mainapp.tests import CommentViewsTest
    import unittest
    
    # Create test suite and run it
    suite = unittest.TestLoader().loadTestsFromTestCase(CommentViewsTest)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print detailed error information if tests failed
    if not result.wasSuccessful():
        print("\nTest failures/errors:")
        for test_case, traceback in result.failures + result.errors:
            print("\n" + "="*80)
            print(f"Test: {test_case.id()}")
            print("-"*80)
            print(traceback)
            print("="*80 + "\n")

if __name__ == "__main__":
    run_tests()
