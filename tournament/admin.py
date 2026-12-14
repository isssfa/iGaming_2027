from django.contrib import admin
from import_export.admin import ImportExportModelAdmin

from .models import TournamentRegistration


@admin.register(TournamentRegistration)
class TournamentRegistrationAdmin(ImportExportModelAdmin):
    list_display = (
        'kind',
        'name',
        'company_name',
        'email',
        'phone',
        'player_type',
        'partnership_interest',
        'source_site',
        'email_sent',
        'created_at',
    )
    list_filter = ('kind', 'player_type', 'position', 'partnership_interest', 'source_site', 'email_sent', 'created_at')
    search_fields = ('name', 'company_name', 'email', 'phone', 'organisation')
    readonly_fields = ('source_site', 'consent', 'email_sent', 'created_at', 'updated_at')
    date_hierarchy = 'created_at'
    fieldsets = (
        ('Registration', {'fields': ('kind', 'name', 'email', 'phone', 'message', 'consent')}),
        ('Player', {'fields': ('organisation', 'player_type', 'position')}),
        ('Partner', {'fields': ('company_name', 'partnership_interest')}),
        ('Status', {'fields': ('source_site', 'email_sent', 'created_at', 'updated_at')}),
    )
