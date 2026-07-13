from django.contrib import admin
from .models import ContactMessage, BlacklistURL, FakeJournal


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'created_at')
    search_fields = ('name', 'email', 'message')
    readonly_fields = ('created_at',)


@admin.register(BlacklistURL)
class BlacklistURLAdmin(admin.ModelAdmin):
    list_display = ('url', 'domain', 'threat_type', 'status', 'confidence_score', 'reported_at')
    list_filter = ('threat_type', 'status', 'reported_at')
    search_fields = ('url', 'domain', 'description', 'source')
    readonly_fields = ('reported_at', 'updated_at')
    ordering = ('-reported_at',)
    
    fieldsets = (
        ('URL Information', {
            'fields': ('url', 'domain')
        }),
        ('Threat Assessment', {
            'fields': ('threat_type', 'status', 'confidence_score')
        }),
        ('Details', {
            'fields': ('description', 'source')
        }),
        ('Timestamps', {
            'fields': ('reported_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(FakeJournal)
class FakeJournalAdmin(admin.ModelAdmin):
    list_display = ('journal_name', 'category', 'issn', 'status', 'confidence_score', 'reported_at')
    list_filter = ('category', 'status', 'reported_at')
    search_fields = ('journal_name', 'url', 'domain', 'issn', 'description')
    readonly_fields = ('reported_at', 'updated_at')
    ordering = ('-reported_at',)
    
    fieldsets = (
        ('Journal Information', {
            'fields': ('journal_name', 'category', 'issn')
        }),
        ('URL Information', {
            'fields': ('url', 'domain')
        }),
        ('Assessment', {
            'fields': ('status', 'confidence_score')
        }),
        ('Details', {
            'fields': ('description', 'source')
        }),
        ('Timestamps', {
            'fields': ('reported_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
