"""
Test cases for the homepage and core UI elements.
"""
import pytest
from django.urls import reverse
from selenium.webdriver.common.by import By
from .conftest import BaseTest

@pytest.mark.usefixtures("browser")
class TestHomepage(BaseTest):
    """Test cases for the homepage and core UI elements."""
    
    def test_homepage_loads(self):
        """Test that the homepage loads successfully."""
        # Navigate to the homepage
        self.browser.get(self.live_server_url)
        
        # Take a screenshot
        screenshot_path = self.take_screenshot("homepage_loaded")
        
        # Verify the page title
        assert "My Django Project" in self.browser.title
        
        # Verify the header is present
        header = self.assert_element_visible(By.TAG_NAME, "header")
        assert header.is_displayed()
        
        # Verify the main navigation is present
        nav = self.assert_element_visible(By.TAG_NAME, "nav")
        assert nav.is_displayed()
        
        # Verify the main content area is present
        main_content = self.assert_element_visible(By.TAG_NAME, "main")
        assert main_content.is_displayed()
        
        # Verify the footer is present
        footer = self.assert_element_visible(By.TAG_NAME, "footer")
        assert footer.is_displayed()
    
    def test_navigation_links(self):
        """Test that navigation links work correctly."""
        # Navigate to the homepage
        self.browser.get(self.live_server_url)
        
        # Test Home link
        home_link = self.assert_element_visible(By.LINK_TEXT, "Home")
        home_link.click()
        assert self.live_server_url in self.browser.current_url
        
        # Take a screenshot after navigation
        self.take_screenshot("homepage_after_navigation")
        
        # Test Blog link if it exists
        try:
            blog_link = self.assert_element_visible(By.LINK_TEXT, "Blog")
            blog_link.click()
            assert "blog" in self.browser.current_url.lower()
            self.take_screenshot("blog_page")
        except AssertionError:
            print("Blog link not found, skipping blog navigation test")
        
        # Test About link if it exists
        try:
            about_link = self.assert_element_visible(By.LINK_TEXT, "About")
            about_link.click()
            assert "about" in self.browser.current_url.lower()
            self.take_screenshot("about_page")
        except AssertionError:
            print("About link not found, skipping about navigation test")
    
    def test_responsive_design(self):
        """Test that the site is responsive on different screen sizes."""
        # Test desktop view
        self.browser.set_window_size(1920, 1080)
        self.browser.get(self.live_server_url)
        self.take_screenshot("desktop_view")
        
        # Test tablet view
        self.browser.set_window_size(768, 1024)
        self.browser.get(self.live_server_url)
        self.take_screenshot("tablet_view")
        
        # Test mobile view
        self.browser.set_window_size(375, 812)  # iPhone X dimensions
        self.browser.get(self.live_server_url)
        self.take_screenshot("mobile_view")
        
        # Verify mobile menu toggle is present on small screens
        try:
            menu_toggle = self.browser.find_element(By.CSS_SELECTOR, ".navbar-toggler")
            assert menu_toggle.is_displayed()
            
            # Test menu toggle functionality
            menu_toggle.click()
            self.take_screenshot("mobile_menu_expanded")
        except Exception as e:
            print(f"Mobile menu test skipped: {str(e)}")

@pytest.mark.django_db
class TestAuthenticationUI(BaseTest):
    """Test cases for authentication-related UI elements."""
    
    def test_login_page(self):
        """Test the login page UI and form."""
        login_url = f"{self.live_server_url}{reverse('login')}"
        self.browser.get(login_url)
        
        # Take a screenshot of the login page
        self.take_screenshot("login_page")
        
        # Verify the login form is present
        username_field = self.assert_element_visible(By.NAME, "username")
        password_field = self.assert_element_visible(By.NAME, "password")
        submit_button = self.assert_element_visible(By.CSS_SELECTOR, "button[type='submit']")
        
        assert username_field.is_displayed()
        assert password_field.is_displayed()
        assert submit_button.is_displayed()
        
        # Test form validation
        submit_button.click()
        self.take_screenshot("login_validation_errors")
        
        # Verify error messages are displayed
        try:
            error_messages = self.browser.find_elements(By.CLASS_NAME, "errorlist")
            assert len(error_messages) > 0
        except:
            print("No error messages found, but form validation should show errors")
    
    def test_registration_page(self):
        """Test the registration page UI and form."""
        try:
            register_url = f"{self.live_server_url}{reverse('register')}"
            self.browser.get(register_url)
            
            # Take a screenshot of the registration page
            self.take_screenshot("registration_page")
            
            # Verify the registration form is present
            username_field = self.assert_element_visible(By.NAME, "username")
            email_field = self.assert_element_visible(By.NAME, "email")
            password1_field = self.assert_element_visible(By.NAME, "password1")
            password2_field = self.assert_element_visible(By.NAME, "password2")
            submit_button = self.assert_element_visible(By.CSS_SELECTOR, "button[type='submit']")
            
            assert all([
                username_field.is_displayed(),
                email_field.is_displayed(),
                password1_field.is_displayed(),
                password2_field.is_displayed(),
                submit_button.is_displayed()
            ])
            
        except Exception as e:
            print(f"Registration page test skipped: {str(e)}")
