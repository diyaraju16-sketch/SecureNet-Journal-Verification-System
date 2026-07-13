from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView, DetailView
from django.db import models
from django.db.models import Q
from django.db import transaction
from django.core.exceptions import PermissionDenied
from .forms import CustomUserCreationForm, UserProfileForm, UserUpdateForm, SecuritySubmissionForm
from .models import CustomUser, UserProfile, SecuritySubmission, PredictionHistory, BlacklistURL, FakeJournal, ContactMessage, JournalPrediction
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .security_decorators import user_owns_submission, user_owns_prediction, user_owns_profile, enforce_user_isolation
import io
import re


def home(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        message_text = request.POST.get('message', '').strip()

        if name and email and message_text:
            ContactMessage.objects.create(
                name=name,
                email=email,
                message=message_text,
            )
            messages.success(request, 'Your message has been sent successfully.')
        else:
            messages.error(request, 'Please fill in all contact form fields.')

        return redirect('user:home')

    return render(request,'index.html')


def privacy_policy_view(request):
    return render(request, 'privacy_policy.html')


def terms_conditions_view(request):
    return render(request, 'terms_conditions.html')


@login_required
def journal_templates_view(request):
    return render(request, 'user/journal_templates.html')


@login_required
def verify_journal_pdf_view(request):
    if request.method != 'POST':
        return redirect('user:journal_templates')

    uploaded_file = request.FILES.get('paper_pdf')
    if not uploaded_file:
        messages.error(request, 'Please upload a PDF file before verification.')
        return redirect('user:journal_templates')

    if not uploaded_file.name.lower().endswith('.pdf'):
        messages.error(request, 'Only PDF files are supported.')
        return redirect('user:journal_templates')

    try:
        from pypdf import PdfReader
    except Exception:
        messages.error(request, 'PDF reader dependency is missing. Please install pypdf.')
        return redirect('user:journal_templates')

    try:
        pdf_stream = io.BytesIO(uploaded_file.read())
        reader = PdfReader(pdf_stream)
        extracted_text_parts = []
        for page in reader.pages:
            extracted_text_parts.append((page.extract_text() or ''))
        extracted_text = '\n'.join(extracted_text_parts)
    except Exception:
        messages.error(request, 'Unable to read this PDF. Please upload a valid text-based PDF.')
        return redirect('user:journal_templates')

    normalized_text = re.sub(r'\s+', ' ', extracted_text).lower()

    required_sections = [
        'Introduction',
        'Literature Review',
        'Methodology',
        'Results',
        'Discussion',
        'Conclusion and Future Scope',
    ]

    section_results = []
    for section in required_sections:
        escaped = re.escape(section.lower())
        escaped = escaped.replace(r'\ ', r'\s+')
        found = re.search(rf'\b{escaped}\b', normalized_text) is not None
        section_results.append({
            'name': section,
            'status': 'ok' if found else 'modify',
            'message': 'OK' if found else 'Need modify',
        })

    all_ok = all(item['status'] == 'ok' for item in section_results)

    if all_ok:
        messages.success(request, 'Structure check complete: all required main sections are present.')
    else:
        messages.warning(request, 'Structure check complete: some required sections need modification.')

    context = {
        'section_results': section_results,
        'verification_done': True,
    }
    return render(request, 'user/journal_templates.html', context)


class RegisterView(CreateView):
    form_class = CustomUserCreationForm
    template_name = 'user/register.html'
    success_url = reverse_lazy('user:login')
    
    def form_valid(self, form):
        with transaction.atomic():
            self.object = form.save()
            UserProfile.objects.get_or_create(user=self.object)
        messages.success(self.request, 'Registration successful! Please login.')
        return redirect(self.get_success_url())
    
    def form_invalid(self, form):
        messages.error(self.request, 'Registration failed. Please correct the errors.')
        return super().form_invalid(form)


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            
            if user is not None:
                login(request, user)
                messages.info(request, f'You are now logged in as {user.username}.')
                return redirect('user:dashboard')
            else:
                messages.error(request, 'Invalid username/email or password.')
        else:
            messages.error(request, 'Invalid username/email or password.')
    else:
        form = AuthenticationForm()
    
    # Add CSS classes to form fields
    form.fields['username'].widget.attrs.update({'class': 'form-input', 'placeholder': 'Enter username or email'})
    form.fields['password'].widget.attrs.update({'class': 'form-input', 'placeholder': 'Enter password'})
    
    return render(request, 'user/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, 'You have successfully logged out.')
    return redirect('user:home')


@login_required
def dashboard_view(request):
    return render(request, 'user/dashboard.html')


@login_required
def tech_view(request):
    return render(request, 'predictions/tech.html')


@login_required
def medical_view(request):
    return render(request, 'predictions/medical.html')


@login_required
def management_view(request):
    return render(request, 'predictions/management.html')


@login_required
def arts_view(request):
    return render(request, 'predictions/arts.html')


@login_required
def engineering_view(request):
    return render(request, 'predictions/engneering.html')


@login_required
def other_view(request):
    return render(request, 'predictions/others.html')


@login_required
@user_owns_profile
def profile_view(request):
    # Strict user isolation - only user can access their own profile
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = UserProfileForm(request.POST, instance=profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile has been updated successfully!')
            return redirect('user:profile')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = UserProfileForm(instance=profile)
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form,
        'profile': profile
    }
    
    return render(request, 'user/profile.html', context)


@login_required
@enforce_user_isolation
def submission_view(request):
    if request.method == 'POST':
        form = SecuritySubmissionForm(request.POST)
        if form.is_valid():
            submission = form.save(commit=False)
            # Enforce user ownership
            submission.user = request.user
            submission.save()
            
            # Trigger prediction analysis (basic integration)
            try:
                analyze_submission(submission)
                messages.success(request, 'Security data submitted successfully! Analysis in progress.')
            except Exception as e:
                messages.warning(request, f'Submission saved, but analysis failed: {str(e)}')
            
            return redirect('user:submission_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = SecuritySubmissionForm()
    
    return render(request, 'user/submission.html', {'form': form})


@login_required
@enforce_user_isolation
def submission_list_view(request):
    # Strict user filtering - only user's submissions
    submissions = SecuritySubmission.objects.filter(user=request.user).order_by('-submitted_at')
    return render(request, 'user/submission_list.html', {'submissions': submissions})


@login_required
@user_owns_submission
def submission_detail_view(request, pk):
    # Additional safety check (decorator already handles this)
    submission = get_object_or_404(SecuritySubmission, pk=pk, user=request.user)
    
    # Double-check ownership for security
    if submission.user != request.user:
        raise PermissionDenied("Access denied: You can only access your own submissions")
    
    return render(request, 'user/submission_detail.html', {'submission': submission})


@login_required
@enforce_user_isolation
def prediction_history_view(request):
    # Get filter parameters
    role_filter = request.GET.get('role', '')
    risk_filter = request.GET.get('risk_level', '')
    date_filter = request.GET.get('date_range', '')
    
    # Base queryset - strictly only user's predictions
    predictions = PredictionHistory.objects.filter(user=request.user)
    
    # Apply filters (only on user's data)
    if role_filter:
        predictions = predictions.filter(user_role=role_filter)
    
    if risk_filter:
        predictions = predictions.filter(risk_level=risk_filter)
    
    if date_filter:
        today = timezone.now().date()
        if date_filter == 'today':
            predictions = predictions.filter(created_at__date=today)
        elif date_filter == 'week':
            week_ago = today - timezone.timedelta(days=7)
            predictions = predictions.filter(created_at__date__gte=week_ago)
        elif date_filter == 'month':
            month_ago = today - timezone.timedelta(days=30)
            predictions = predictions.filter(created_at__date__gte=month_ago)
    
    # Order by most recent
    predictions = predictions.order_by('-created_at')
    
    # Get filter options - only from user's data
    role_options = PredictionHistory.objects.filter(user=request.user).values_list('user_role', flat=True).distinct()
    risk_options = PredictionHistory.RISK_LEVEL_CHOICES
    
    context = {
        'predictions': predictions,
        'role_options': role_options,
        'risk_options': risk_options,
        'current_role': role_filter,
        'current_risk': risk_filter,
        'current_date': date_filter,
    }
    
    return render(request, 'user/prediction_history.html', context)


@login_required
@user_owns_prediction
def prediction_detail_view(request, pk):
    # Additional safety check (decorator already handles this)
    prediction = get_object_or_404(PredictionHistory, pk=pk, user=request.user)
    
    # Double-check ownership for security
    if prediction.user != request.user:
        raise PermissionDenied("Access denied: You can only access your own predictions")
    
    return render(request, 'user/prediction_detail.html', {'prediction': prediction})


def analyze_submission(submission):
    """
    Enhanced prediction pipeline integration that stores results in PredictionHistory.
    """
    import random
    import time
    
    # Update status to analyzing
    submission.status = 'analyzing'
    submission.save()
    
    # Start timing
    start_time = time.time()
    
    # Simulate analysis (replace with actual ML model)
    time.sleep(1)  # Simulate processing time
    
    # Generate mock prediction score (0-1)
    prediction_score = random.uniform(0.1, 0.9)
    
    # Determine risk level based on score
    if prediction_score > 0.7:
        risk_level = "high"
        recommendation = "Immediate action required. Isolate affected systems and conduct forensic analysis."
    elif prediction_score > 0.4:
        risk_level = "medium"
        recommendation = "Monitor closely and implement additional security measures."
    else:
        risk_level = "low"
        recommendation = "Continue monitoring and review security protocols."
    
    # Generate confidence level
    confidence_level = random.uniform(0.7, 0.95)
    
    # Generate detailed analysis result
    prediction_result = f"""
Risk Assessment: {risk_level.upper()}
Prediction Score: {prediction_score:.2f}
Confidence Level: {confidence_level:.2f}

Analysis Summary:
Based on the provided indicators and threat level assessment, our analysis indicates a {risk_level} 
risk level for potential security breach.

Key Findings:
- Threat Level: {submission.get_threat_level_display()}
- Organization: {submission.organization}
- Role Context: {submission.get_role_display()}
- Affected Systems: {submission.affected_systems[:100]}...

Recommendations:
{recommendation}

Next Steps:
1. Review and validate all provided indicators
2. Implement appropriate containment measures
3. Update incident response protocols
4. Schedule follow-up assessment in 24-48 hours
"""
    
    # Calculate processing time
    processing_time = int((time.time() - start_time) * 1000)  # Convert to milliseconds
    
    # Store in PredictionHistory
    prediction_history = PredictionHistory.objects.create(
        user=submission.user,
        submission=submission,
        organization=submission.organization,
        user_role=submission.role,
        threat_level=submission.threat_level,
        description=submission.description,
        affected_systems=submission.affected_systems,
        indicators=submission.indicators,
        prediction_score=prediction_score,
        risk_level=risk_level,
        confidence_level=confidence_level,
        prediction_result=prediction_result,
        processing_time_ms=processing_time,
        model_version="v1.0"
    )
    
    # Update submission with results
    submission.prediction_score = prediction_score
    submission.prediction_result = prediction_result
    submission.status = 'completed'
    submission.analyzed_at = timezone.now()
    submission.save()
    
    return prediction_history


@login_required
def blacklist_search_view(request):
    """
    Search view for blacklist URLs. Users can only search, admins add URLs through admin panel.
    """
    search_query = request.GET.get('search', '').strip()
    
    # Base queryset - only active URLs for users
    blacklist_urls = BlacklistURL.objects.filter(status='active')
    
    # Apply search filter
    if search_query:
        blacklist_urls = blacklist_urls.filter(
            Q(url__icontains=search_query) |
            Q(domain__icontains=search_query)
        )
    
    # Order by most recently reported
    blacklist_urls = blacklist_urls.order_by('-reported_at')
    
    context = {
        'blacklist_urls': blacklist_urls,
        'search_query': search_query,
        'total_count': blacklist_urls.count(),
    }
    
    return render(request, 'user/blacklist_search.html', context)


@login_required
def tech_fake_journal_view(request):
    """
    Search view for fake technology journals. Users can only search, admins add journals through admin panel.
    """
    search_query = request.GET.get('search', '').strip()
    
    # Base queryset - only active tech journals for users
    fake_journals = FakeJournal.objects.filter(status='active', category='tech')
    
    # Apply search filter
    if search_query:
        fake_journals = fake_journals.filter(
            Q(journal_name__icontains=search_query) |
            Q(url__icontains=search_query) |
            Q(domain__icontains=search_query) |
            Q(issn__icontains=search_query)
        )
    
    # Order by most recently reported
    fake_journals = fake_journals.order_by('-reported_at')
    
    context = {
        'fake_journals': fake_journals,
        'search_query': search_query,
    }
    
    return render(request, 'user/tech_fake_journal.html', context)
@login_required
def journal_prediction_history_view(request):
    """
    Display the history of journal predictions for the current user.
    """
    # Get all predictions for the current user
    predictions = JournalPrediction.objects.filter(user=request.user).order_by('-created_at')
    
    # Filter by category if provided
    category_filter = request.GET.get('category', '')
    if category_filter:
        predictions = predictions.filter(category=category_filter)
        
    # Filter by status if provided
    status_filter = request.GET.get('status', '')
    if status_filter:
        predictions = predictions.filter(verdict=status_filter)
        
    context = {
        'predictions': predictions,
        'category_filter': category_filter,
        'status_filter': status_filter,
        'categories': JournalPrediction.CATEGORY_CHOICES,
        'statuses': JournalPrediction.VERDICT_CHOICES,
    }
    return render(request, 'user/journal_history.html', context)
