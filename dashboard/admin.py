from django.contrib import admin
from .models import DashboardPermission


@admin.register(DashboardPermission)
class DashboardPermissionAdmin(admin.ModelAdmin):
    list_display = ('user', 'tab_name', 'is_enabled')
    list_filter = ('tab_name', 'is_enabled')
    search_fields = ('user__username', 'tab_name')
    list_editable = ('is_enabled',)