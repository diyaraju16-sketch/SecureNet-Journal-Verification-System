from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.core.exceptions import PermissionDenied
from .models import SecuritySubmission, PredictionHistory, UserProfile
from .forms import SecuritySubmissionForm

User = get_user_model()


class UserAccessControlTestCase(TestCase):
    """
    Test cases to verify strict user access control and prevent cross-user data access.
    """
    
    def setUp(self):
        """Set up test users and data."""
        self.client = Client()
        
        # Create two test users
        self.user1 = User.objects.create_user(
            username='user1',
            email='user1@example.com',
            password='testpass123'
        )
        
        self.user2 = User.objects.create_user(
            username='user2', 
            email='user2@example.com',
            password='testpass123'
        )
        
        # Create profiles
        UserProfile.objects.create(user=self.user1)
        UserProfile.objects.create(user=self.user2)
        
        # Create test submission for user1
        self.submission1 = SecuritySubmission.objects.create(
            user=self.user1,
            organization='Test Org 1',
            role='admin',
            threat_level='high',
            description='Test description 1',
            affected_systems='Test systems 1',
            indicators='192.168.1.1'
        )
        
        # Create test submission for user2
        self.submission2 = SecuritySubmission.objects.create(
            user=self.user2,
            organization='Test Org 2',
            role='security_analyst',
            threat_level='medium',
            description='Test description 2',
            affected_systems='Test systems 2',
            indicators='10.0.0.1'
        )
        
        # Create test prediction for user1
        self.prediction1 = PredictionHistory.objects.create(
            user=self.user1,
            submission=self.submission1,
            organization='Test Org 1',
            user_role='admin',
            threat_level='high',
            description='Test description 1',
            affected_systems='Test systems 1',
            indicators='192.168.1.1',
            prediction_score=0.8,
            risk_level='high',
            confidence_level=0.9,
            prediction_result='Test result 1',
            processing_time_ms=1500,
            model_version='v1.0'
        )
    
    def test_user_can_only_access_own_submissions_list(self):
        """Test that users can only see their own submissions in list view."""
        self.client.login(username='user1', password='testpass123')
        
        response = self.client.get(reverse('user:submission_list'))
        
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Org 1')
        self.assertNotContains(response, 'Test Org 2')
    
    def test_user_cannot_access_other_users_submission_detail(self):
        """Test that users cannot access other users' submission details."""
        self.client.login(username='user1', password='testpass123')
        
        # Try to access user2's submission
        response = self.client.get(reverse('user:submission_detail', kwargs={'pk': self.submission2.pk}))
        
        # Should return 404 or permission denied
        self.assertEqual(response.status_code, 404)
    
    def test_user_can_access_own_submission_detail(self):
        """Test that users can access their own submission details."""
        self.client.login(username='user1', password='testpass123')
        
        response = self.client.get(reverse('user:submission_detail', kwargs={'pk': self.submission1.pk}))
        
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Org 1')
    
    def test_user_can_only_access_own_predictions_list(self):
        """Test that users can only see their own predictions in list view."""
        self.client.login(username='user1', password='testpass123')
        
        response = self.client.get(reverse('user:prediction_history'))
        
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Org 1')
        self.assertNotContains(response, 'Test Org 2')
    
    def test_user_cannot_access_other_users_prediction_detail(self):
        """Test that users cannot access other users' prediction details."""
        self.client.login(username='user2', password='testpass123')
        
        # Try to access user1's prediction
        response = self.client.get(reverse('user:prediction_detail', kwargs={'pk': self.prediction1.pk}))
        
        # Should return 404 or permission denied
        self.assertEqual(response.status_code, 404)
    
    def test_user_can_access_own_prediction_detail(self):
        """Test that users can access their own prediction details."""
        self.client.login(username='user1', password='testpass123')
        
        response = self.client.get(reverse('user:prediction_detail', kwargs={'pk': self.prediction1.pk}))
        
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Org 1')
    
    def test_submission_form_assigns_correct_user(self):
        """Test that submission form assigns the correct user."""
        self.client.login(username='user1', password='testpass123')
        
        form_data = {
            'organization': 'New Org',
            'role': 'security_analyst',
            'threat_level': 'low',
            'description': 'New description',
            'affected_systems': 'New systems',
            'indicators': '127.0.0.1'
        }
        
        response = self.client.post(reverse('user:submission'), form_data)
        
        # Check that submission was created with correct user
        new_submission = SecuritySubmission.objects.filter(organization='New Org').first()
        self.assertIsNotNone(new_submission)
        self.assertEqual(new_submission.user, self.user1)
    
    def test_unauthenticated_user_cannot_access_protected_views(self):
        """Test that unauthenticated users are redirected from protected views."""
        protected_urls = [
            reverse('user:submission'),
            reverse('user:submission_list'),
            reverse('user:prediction_history'),
            reverse('user:profile'),
        ]
        
        for url in protected_urls:
            response = self.client.get(url)
            # Should redirect to login
            self.assertEqual(response.status_code, 302)
    
    def test_user_isolation_in_queryset_filtering(self):
        """Test that queryset filtering properly isolates user data."""
        self.client.login(username='user1', password='testpass123')
        
        # Test submission queryset
        submissions = SecuritySubmission.objects.filter(user=self.user1)
        self.assertEqual(submissions.count(), 1)
        self.assertEqual(submissions.first().organization, 'Test Org 1')
        
        # Test prediction queryset
        predictions = PredictionHistory.objects.filter(user=self.user1)
        self.assertEqual(predictions.count(), 1)
        self.assertEqual(predictions.first().organization, 'Test Org 1')
    
    def test_cross_user_data_leak_prevention(self):
        """Test that cross-user data leaks are prevented."""
        self.client.login(username='user1', password='testpass123')
        
        # Try to access user2's data directly via model lookup
        # This should not be possible through views, but test model-level isolation
        user2_submissions = SecuritySubmission.objects.filter(user=self.user2)
        self.assertEqual(user2_submissions.count(), 1)
        
        # But user1's views should never show user2's data
        response = self.client.get(reverse('user:submission_list'))
        self.assertNotContains(response, 'Test Org 2')


class SecurityMiddlewareTestCase(TestCase):
    """Test security middleware functionality."""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_security_headers_added(self):
        """Test that security headers are added to responses."""
        self.client.login(username='testuser', password='testpass123')
        
        response = self.client.get(reverse('user:submission_list'))
        
        # Check for security headers
        self.assertIn('X-User-Isolation', response)
        self.assertIn('X-Content-Type-Options', response)
        self.assertIn('X-Frame-Options', response)
