"""
Pytest configuration and fixtures for UI testing with Selenium.
"""
import os
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options
from django.contrib.staticfiles.testing import StaticLiveServerTestCase

# Ensure screenshots directory exists
SCREENSHOTS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'test_screenshots')
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

@pytest.fixture(scope="class")
def browser(request):
    """
    Fixture to initialize and provide a Selenium WebDriver instance.
    Automatically handles cleanup after tests complete.
    """
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service as ChromeService
    from webdriver_manager.chrome import ChromeDriverManager
    from selenium.webdriver.chrome.options import Options
    
    chrome_options = Options()
    
    # Run in headless mode by default (no browser window)
    if os.getenv('SHOW_BROWSER', 'false').lower() != 'true':
        chrome_options.add_argument("--headless")
    
    # Additional options for stability
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    
    # Set up the Chrome WebDriver
    try:
        # Try to use the ChromeDriverManager to automatically manage the driver
        service = ChromeService(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
    except Exception as e:
        print(f"Error initializing Chrome WebDriver: {e}")
        # Fallback to system ChromeDriver if available
        try:
            driver = webdriver.Chrome(options=chrome_options)
        except Exception as e:
            print(f"Failed to initialize Chrome WebDriver: {e}")
            raise
    
    # Store the driver in the class for cleanup
    request.cls.browser = driver
    
    # Return the driver
    yield driver
    
    # Cleanup: close the browser
    driver.quit()

@pytest.fixture(autouse=True)
def setup_teardown():
    """
    Setup and teardown for each test.
    """
    # Setup code (runs before each test)
    yield
    # Teardown code (runs after each test)
    pass

class BaseTest(StaticLiveServerTestCase):
    """
    Base test class that sets up the test environment.
    """
    fixtures = []  # Add any fixtures needed for tests
    
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.live_server_url = f"http://localhost:{cls.server_thread.port}"
    
    def take_screenshot(self, name):
        """
        Take a screenshot and save it to the screenshots directory.
        
        Args:
            name (str): Name for the screenshot file (without extension)
            
        Returns:
            str: Path to the saved screenshot
        """
        if not hasattr(self, 'browser'):
            raise AttributeError("Browser not initialized. Make sure to use the 'browser' fixture.")
            
        # Ensure the screenshots directory exists
        os.makedirs(SCREENSHOTS_DIR, exist_ok=True)
        
        # Create a descriptive filename
        timestamp = self.browser.execute_script("return new Date().toISOString()").replace(':', '-')
        filename = f"{name}_{timestamp}.png"
        filepath = os.path.join(SCREENSHOTS_DIR, filename)
        
        # Take and save the screenshot
        self.browser.save_screenshot(filepath)
        print(f"Screenshot saved to: {filepath}")
        return filepath
    
    def assert_element_visible(self, by, value, timeout=10):
        """
        Assert that an element is visible on the page.
        
        Args:
            by: Selenium By strategy (e.g., By.ID, By.CSS_SELECTOR)
            value: The value to locate the element
            timeout: Maximum time to wait for the element (seconds)
            
        Returns:
            WebElement: The found element
        """
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        from selenium.common.exceptions import TimeoutException
        
        try:
            element = WebDriverWait(self.browser, timeout).until(
                EC.visibility_of_element_located((by, value))
            )
            return element
        except TimeoutException:
            # Take a screenshot on failure
            self.take_screenshot("element_not_found")
            raise AssertionError(f"Element not found: {by}={value}")
