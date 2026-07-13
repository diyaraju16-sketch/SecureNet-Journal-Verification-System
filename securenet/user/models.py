from django.db import models
from django.contrib.auth.models import AbstractUser
from django.urls import reverse


class CustomUser(AbstractUser):
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=30, blank=True)
    last_name = models.CharField(max_length=30, blank=True)
    date_joined = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
    
    def __str__(self):
        return self.email
    
    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip()
    
    def get_short_name(self):
        return self.first_name


class UserProfile(models.Model):
    SECURITY_LEVEL_CHOICES = [
        ('basic', 'Basic'),
        ('standard', 'Standard'),
        ('advanced', 'Advanced'),
        ('enterprise', 'Enterprise'),
    ]
    
    ALERT_PREFERENCE_CHOICES = [
        ('email', 'Email'),
        ('sms', 'SMS'),
        ('both', 'Email and SMS'),
        ('none', 'No Alerts'),
    ]
    
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='profile')
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    security_level = models.CharField(max_length=20, choices=SECURITY_LEVEL_CHOICES, default='basic')
    alert_preference = models.CharField(max_length=20, choices=ALERT_PREFERENCE_CHOICES, default='email')
    bio = models.TextField(max_length=500, blank=True)
    location = models.CharField(max_length=100, blank=True)
    website = models.URLField(blank=True)
    linkedin_profile = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'
    
    def __str__(self):
        return f"{self.user.username}'s Profile"
    
    def get_absolute_url(self):
        return reverse('user:profile')


class SecuritySubmission(models.Model):
    THREAT_LEVEL_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending Analysis'),
        ('analyzing', 'Analyzing'),
        ('completed', 'Analysis Complete'),
        ('failed', 'Analysis Failed'),
    ]
    
    ROLE_CHOICES = [
        ('admin', 'Administrator'),
        ('security_analyst', 'Security Analyst'),
        ('network_admin', 'Network Administrator'),
        ('it_manager', 'IT Manager'),
        ('developer', 'Developer'),
        ('other', 'Other'),
    ]
    
    # Core fields
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='security_submissions')
    organization = models.CharField(max_length=200, help_text="Organization name")
    role = models.CharField(max_length=50, choices=ROLE_CHOICES, help_text="Your role in the organization")
    
    # Security data fields
    threat_level = models.CharField(max_length=20, choices=THREAT_LEVEL_CHOICES, help_text="Perceived threat level")
    description = models.TextField(help_text="Detailed description of the security incident or concern")
    affected_systems = models.TextField(help_text="Systems or networks affected")
    indicators = models.TextField(help_text="IOCs, IPs, domains, or other indicators")
    
    # Metadata
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    prediction_score = models.FloatField(null=True, blank=True, help_text="Breach prediction score (0-1)")
    prediction_result = models.TextField(null=True, blank=True, help_text="Detailed prediction analysis")
    
    # Timestamps
    submitted_at = models.DateTimeField(auto_now_add=True)
    analyzed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = 'Security Submission'
        verbose_name_plural = 'Security Submissions'
        ordering = ['-submitted_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.organization} - {self.submitted_at.strftime('%Y-%m-%d %H:%M')}"
    
    def get_absolute_url(self):
        return reverse('user:submission_detail', kwargs={'pk': self.pk})


class PredictionHistory(models.Model):
    RISK_LEVEL_CHOICES = [
        ('low', 'Low Risk'),
        ('medium', 'Medium Risk'),
        ('high', 'High Risk'),
        ('critical', 'Critical Risk'),
    ]
    
    # Core relationship
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='prediction_history')
    submission = models.ForeignKey(SecuritySubmission, on_delete=models.CASCADE, related_name='prediction_records', null=True, blank=True)
    
    # Input data snapshot
    organization = models.CharField(max_length=200)
    user_role = models.CharField(max_length=50)
    threat_level = models.CharField(max_length=20)
    description = models.TextField()
    affected_systems = models.TextField()
    indicators = models.TextField(blank=True)
    
    # Prediction results
    prediction_score = models.FloatField(help_text="Breach prediction score (0-1)")
    risk_level = models.CharField(max_length=20, choices=RISK_LEVEL_CHOICES)
    confidence_level = models.FloatField(help_text="Confidence in prediction (0-1)")
    prediction_result = models.TextField(help_text="Detailed prediction analysis")
    
    # Processing metadata
    processing_time_ms = models.IntegerField(help_text="Processing time in milliseconds")
    model_version = models.CharField(max_length=50, default="v1.0")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Prediction History'
        verbose_name_plural = 'Prediction Histories'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['user_role']),
            models.Index(fields=['risk_level']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.organization} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"
    
    def get_absolute_url(self):
        return reverse('user:prediction_detail', kwargs={'pk': self.pk})


class BlacklistURL(models.Model):
    THREAT_TYPE_CHOICES = [
        ('phishing', 'Phishing'),
        ('malware', 'Malware'),
        ('scam', 'Scam'),
        ('fake_news', 'Fake News'),
        ('predatory_journal', 'Predatory Journal'),
        ('suspicious', 'Suspicious'),
        ('other', 'Other'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('under_review', 'Under Review'),
    ]
    
    url = models.URLField(unique=True, help_text="The blacklisted URL")
    domain = models.CharField(max_length=255, help_text="Domain name extracted from URL")
    threat_type = models.CharField(max_length=20, choices=THREAT_TYPE_CHOICES, help_text="Type of threat")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    description = models.TextField(help_text="Description of why this URL is blacklisted")
    source = models.CharField(max_length=200, help_text="Source of the blacklist entry")
    confidence_score = models.FloatField(default=0.0, help_text="Confidence score (0-1)")
    reported_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Blacklist URL'
        verbose_name_plural = 'Blacklist URLs'
        ordering = ['-reported_at']
        indexes = [
            models.Index(fields=['domain']),
            models.Index(fields=['threat_type']),
            models.Index(fields=['status']),
        ]
    
    def __str__(self):
        return f"{self.url} ({self.threat_type})"
    
    def save(self, *args, **kwargs):
        # Extract domain from URL if not provided
        if not self.domain and self.url:
            from urllib.parse import urlparse
            parsed = urlparse(self.url)
            self.domain = parsed.netloc.lower()
        super().save(*args, **kwargs)


class FakeJournal(models.Model):
    CATEGORY_CHOICES = [
        ('tech', 'Technology'),
        ('medical', 'Medical'),
        ('arts', 'Arts & Humanities'),
        ('engineering', 'Engineering'),
        ('management', 'Management'),
        ('other', 'Other'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('under_review', 'Under Review'),
    ]
    
    url = models.URLField(unique=True, help_text="The fake journal URL")
    domain = models.CharField(max_length=255, help_text="Domain name extracted from URL")
    journal_name = models.CharField(max_length=200, help_text="Name of the fake journal")
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, help_text="Academic category")
    issn = models.CharField(max_length=20, blank=True, null=True, help_text="ISSN number if available")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    description = models.TextField(help_text="Description of why this journal is considered fake")
    source = models.CharField(max_length=200, help_text="Source of the fake journal entry")
    confidence_score = models.FloatField(default=0.0, help_text="Confidence score (0-1)")
    reported_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Fake Journal'
        verbose_name_plural = 'Fake Journals'
        ordering = ['-reported_at']
        indexes = [
            models.Index(fields=['domain']),
            models.Index(fields=['category']),
            models.Index(fields=['status']),
        ]
    
    def __str__(self):
        return f"{self.journal_name} ({self.category})"
    
    def save(self, *args, **kwargs):
        # Extract domain from URL if not provided
        if not self.domain and self.url:
            from urllib.parse import urlparse
            parsed = urlparse(self.url)
            self.domain = parsed.netloc.lower()
        super().save(*args, **kwargs)


class ContactMessage(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField()
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Contact Message'
        verbose_name_plural = 'Contact Messages'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.email}"


class JournalPrediction(models.Model):
    CATEGORY_CHOICES = [
        ('tech', 'Technology'),
        ('medical', 'Medical'),
        ('arts', 'Arts & Humanities'),
        ('engineering', 'Engineering'),
        ('management', 'Management'),
        ('other', 'Other'),
    ]

    VERDICT_CHOICES = [
        ('original', 'Verified Original'),
        ('suspicious', 'Suspicious'),
        ('fake', 'Fake/Predatory'),
    ]

    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='journal_predictions')
    journal_url = models.URLField(max_length=500)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    risk_score = models.IntegerField()
    verdict = models.CharField(max_length=20, choices=VERDICT_CHOICES)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Journal Prediction'
        verbose_name_plural = 'Journal Predictions'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.journal_url} ({self.verdict})"

    def save(self, *args, **kwargs):
        # Automatically determine verification based on verdict
        if self.verdict == 'original':
            self.is_verified = True
        else:
            self.is_verified = False
        super().save(*args, **kwargs)
