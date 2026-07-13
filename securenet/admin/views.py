import json, csv
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum
from user.models import CustomUser, SecuritySubmission, PredictionHistory, ContactMessage, BlacklistURL, FakeJournal, JournalPrediction

def admin_login_view(request):
    """
    Custom admin login view for SecureNet admin portal
    """
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        
        if form.is_valid():
            user = form.get_user()
            if user is not None and user.is_staff:
                login(request, user)
                messages.success(request, f'Welcome back, {user.username}!')
                return redirect('admin_portal:dashboard')
            else:
                messages.error(request, 'Invalid username or password, or you do not have admin privileges.')
        else:
            messages.error(request, 'Invalid form submission. Please try again.')
    else:
        form = AuthenticationForm()
    
    return render(request, 'admin/login.html', {'form': form})

@login_required
def admin_logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('adminlogin')

@login_required
def admin_dashboard_view(request):
    total_users = CustomUser.objects.count()
    total_journals = SecuritySubmission.objects.count()
    fake_journals = FakeJournal.objects.count()
    total_messages = ContactMessage.objects.count()
    
    recent_users = CustomUser.objects.order_by('-date_joined')[:5]
    recent_activities = JournalPrediction.objects.all().order_by('-created_at')[:10]
    
    context = {
        'total_users': total_users,
        'total_journals_verified': total_journals,
        'total_fake_journals': fake_journals,
        'total_messages': total_messages,
        'recent_users': recent_users,
        'recent_activities': recent_activities,
        'active_section': 'dashboard'
    }
    return render(request, 'admin/admin.html', context)

@login_required
def admin_users_view(request):
    users = CustomUser.objects.all().order_by('-date_joined')
    context = {
        'users': users,
        'active_section': 'users'
    }
    return render(request, 'admin/admin.html', context)

@login_required
def admin_approve_user(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    user.is_active = True
    user.save()
    messages.success(request, f'User {user.username} has been approved.')
    return redirect('admin_portal:users')

@login_required
def admin_deactivate_user(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    if user == request.user:
        messages.error(request, 'You cannot deactivate your own account.')
        return redirect('admin_portal:users')
    user.is_active = False
    user.save()
    messages.warning(request, f'User {user.username} has been deactivated.')
    return redirect('admin_portal:users')

@login_required
def admin_delete_user(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    if user == request.user:
        messages.error(request, 'You cannot delete your own account.')
        return redirect('admin_portal:users')
    username = user.username
    user.delete()
    messages.error(request, f'User {username} has been deleted.')
    return redirect('admin_portal:users')

@login_required
def admin_monitoring_view(request):
    # Get filters
    category = request.GET.get('category', '')
    status = request.GET.get('status', '')
    
    # Base queryset
    predictions = JournalPrediction.objects.all()
    
    # Apply filters
    if category:
        predictions = predictions.filter(category=category)
    if status:
        predictions = predictions.filter(verdict=status)
        
    predictions = predictions.order_by('-created_at')
    
    context = {
        'predictions': predictions,
        'active_section': 'monitoring',
        'category_filter': category,
        'status_filter': status,
        'categories': JournalPrediction.CATEGORY_CHOICES,
        'statuses': JournalPrediction.VERDICT_CHOICES,
    }
    return render(request, 'admin/admin.html', context)

@login_required
def admin_blacklist_view(request):
    blacklist = BlacklistURL.objects.all().order_by('-reported_at')
    context = {
        'blacklist': blacklist,
        'active_section': 'blacklist'
    }
    return render(request, 'admin/admin.html', context)

@login_required
def admin_add_blacklist(request):
    if request.method == 'POST':
        url = request.POST.get('url')
        threat_type = request.POST.get('threat_type', 'predatory_journal')
        description = request.POST.get('description', '')
        
        if url:
            BlacklistURL.objects.create(
                url=url,
                threat_type=threat_type,
                description=description,
                source='Admin'
            )
            messages.success(request, 'Blacklist entry added.')
    return redirect('admin_portal:blacklist')

@login_required
def admin_delete_blacklist(request, item_id):
    item = get_object_or_404(BlacklistURL, id=item_id)
    item.delete()
    messages.success(request, 'Blacklist entry removed.')
    return redirect('admin_portal:blacklist')

@login_required
def admin_reports_view(request):
    from django.db.models import Count
    
    total_users = CustomUser.objects.count()
    total_verified = SecuritySubmission.objects.count()
    total_fake = FakeJournal.objects.count()
    
    # Category Analytics
    category_data = JournalPrediction.objects.values('category').annotate(count=Count('category'))
    cat_labels = []
    cat_counts = []
    
    # Map category codes to display names
    cat_map = dict(JournalPrediction.CATEGORY_CHOICES)
    for item in category_data:
        cat_labels.append(cat_map.get(item['category'], item['category']))
        cat_counts.append(item['count'])
        
    # Verdict Analytics
    verdict_data = JournalPrediction.objects.values('verdict').annotate(count=Count('verdict'))
    verdict_labels = []
    verdict_counts = []
    
    # Map verdict codes to display names
    verdict_map = dict(JournalPrediction.VERDICT_CHOICES)
    for item in verdict_data:
        verdict_labels.append(verdict_map.get(item['verdict'], item['verdict']))
        verdict_counts.append(item['count'])
    
    context = {
        'total_users': total_users,
        'total_verified': total_verified,
        'total_fake': total_fake,
        'active_section': 'reports',
        'cat_labels': json.dumps(cat_labels),
        'cat_counts': json.dumps(cat_counts),
        'verdict_labels': json.dumps(verdict_labels),
        'verdict_counts': json.dumps(verdict_counts),
    }
    return render(request, 'admin/admin.html', context)

@login_required
def admin_messages_view(request):
    messages_list = ContactMessage.objects.all().order_by('-created_at')
    context = {
        'messages_list': messages_list,
        'active_section': 'messages'
    }
    return render(request, 'admin/admin.html', context)

@login_required
def admin_export_predictions_csv(request):
    """
    Generate CSV of journal predictions with current filters applied.
    """
    from django.utils import timezone
    # Get same filters as monitoring view
    category = request.GET.get('category', '')
    status = request.GET.get('status', '')
    
    predictions = JournalPrediction.objects.all()
    if category:
        predictions = predictions.filter(category=category)
    if status:
        predictions = predictions.filter(verdict=status)
        
    predictions = predictions.order_by('-created_at')
    
    # Generate CSV response
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="journal_predictions_export_{timezone.now().strftime("%Y%m%d_%H%M")}.csv"'
    
    writer = csv.writer(response)
    # Header
    writer.writerow(['Journal URL', 'User', 'Category', 'Status', 'Risk Score', 'Verified', 'Created At'])
    
    for p in predictions:
        writer.writerow([
            p.journal_url,
            p.user.username,
            p.get_category_display(),
            p.get_verdict_display(),
            f"{p.risk_score}%",
            'Yes' if p.is_verified else 'No',
            p.created_at.strftime('%Y-%m-%d %H:%M:%S')
        ])
        
    return response