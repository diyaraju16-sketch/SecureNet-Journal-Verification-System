from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser, UserProfile, SecuritySubmission


class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=False)
    last_name = forms.CharField(max_length=30, required=False)
    
    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'first_name', 'last_name', 'password1', 'password2')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-input', 'placeholder': 'Enter username'})
        self.fields['email'].widget.attrs.update({'class': 'form-input', 'placeholder': 'Enter email'})
        self.fields['first_name'].widget.attrs.update({'class': 'form-input', 'placeholder': 'Enter first name'})
        self.fields['last_name'].widget.attrs.update({'class': 'form-input', 'placeholder': 'Enter last name'})
        self.fields['password1'].widget.attrs.update({'class': 'form-input', 'placeholder': 'Enter password'})
        self.fields['password2'].widget.attrs.update({'class': 'form-input', 'placeholder': 'Confirm password'})
        
        for fieldname in ['username', 'email', 'password1', 'password2']:
            self.fields[fieldname].help_text = None
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if CustomUser.objects.filter(email=email).exists():
            raise forms.ValidationError('This email is already in use.')
        return email


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['phone_number', 'security_level', 'alert_preference', 'bio', 'location', 'website', 'linkedin_profile']
        widgets = {
            'phone_number': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Enter phone number'}),
            'security_level': forms.Select(attrs={'class': 'form-input'}),
            'alert_preference': forms.Select(attrs={'class': 'form-input'}),
            'bio': forms.Textarea(attrs={'class': 'form-input', 'rows': 4, 'placeholder': 'Tell us about yourself'}),
            'location': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Enter your location'}),
            'website': forms.URLInput(attrs={'class': 'form-input', 'placeholder': 'https://yourwebsite.com'}),
            'linkedin_profile': forms.URLInput(attrs={'class': 'form-input', 'placeholder': 'https://linkedin.com/in/yourprofile'}),
        }
    
    def clean_phone_number(self):
        phone = self.cleaned_data.get('phone_number')
        if phone:
            # Basic phone number validation
            import re
            phone_pattern = re.compile(r'^\+?1?\d{9,15}$')
            if not phone_pattern.match(phone.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')):
                raise forms.ValidationError('Please enter a valid phone number.')
        return phone
    
    def clean_website(self):
        website = self.cleaned_data.get('website')
        if website and not website.startswith(('http://', 'https://')):
            raise forms.ValidationError('Website URL must start with http:// or https://')
        return website
    
    def clean_linkedin_profile(self):
        linkedin = self.cleaned_data.get('linkedin_profile')
        if linkedin and 'linkedin.com' not in linkedin:
            raise forms.ValidationError('Please enter a valid LinkedIn profile URL.')
        return linkedin


class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'first_name', 'last_name']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Enter username'}),
            'email': forms.EmailInput(attrs={'class': 'form-input', 'placeholder': 'Enter email'}),
            'first_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Enter first name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Enter last name'}),
        }
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if CustomUser.objects.filter(email=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('This email is already in use.')
        return email


class SecuritySubmissionForm(forms.ModelForm):
    class Meta:
        model = SecuritySubmission
        fields = ['organization', 'role', 'threat_level', 'description', 'affected_systems', 'indicators']
        widgets = {
            'organization': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Enter organization name'}),
            'role': forms.Select(attrs={'class': 'form-input'}),
            'threat_level': forms.Select(attrs={'class': 'form-input'}),
            'description': forms.Textarea(attrs={'class': 'form-input', 'rows': 4, 'placeholder': 'Provide detailed description of the security incident or concern'}),
            'affected_systems': forms.Textarea(attrs={'class': 'form-input', 'rows': 3, 'placeholder': 'List affected systems, networks, or applications'}),
            'indicators': forms.Textarea(attrs={'class': 'form-input', 'rows': 3, 'placeholder': 'IP addresses, domains, file hashes, or other indicators of compromise'}),
        }
    
    def clean_description(self):
        description = self.cleaned_data.get('description')
        if len(description) < 50:
            raise forms.ValidationError('Description must be at least 50 characters long.')
        return description
    
    def clean_affected_systems(self):
        affected_systems = self.cleaned_data.get('affected_systems')
        if len(affected_systems) < 10:
            raise forms.ValidationError('Please provide more details about affected systems.')
        return affected_systems
