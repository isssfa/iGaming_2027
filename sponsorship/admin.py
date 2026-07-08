from django.contrib import admin
from .models import Sponsorship, SponsorshipCategory
from import_export.admin import ImportExportModelAdmin


@admin.register(SponsorshipCategory)
class SponsorshipCategoryAdmin(ImportExportModelAdmin):
    list_display = ('name', 'added_by', 'created_at', 'updated_at')
    search_fields = ('name',)
    readonly_fields = ('added_by', 'created_at', 'updated_at')
    fieldsets = (
        (None, {
            'fields': ('name',)
        }),
        ('Audit Information', {
            'fields': ('added_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )

    def save_model(self, request, obj, form, change):
        if not change:
            obj.added_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(Sponsorship)
class SponsorshipAdmin(ImportExportModelAdmin):
    list_display = ['title', 'category', 'price', 'status', 'icon', 'created_at', 'added_by']
    list_filter = ('category', 'status')
    readonly_fields = ['created_at', 'updated_at', 'added_by', 'total_sold']

    def save_model(self, request, obj, form, change):
        if not obj.pk:
            obj.added_by = request.user
        super().save_model(request, obj, form, change)
