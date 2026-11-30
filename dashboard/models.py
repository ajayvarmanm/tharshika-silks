
from django.conf import settings
from django.db import models


class DashboardPermission(models.Model):

    TAB_CHOICES = [
    ('dashboard', 'Dashboard'),
    ('products', 'Products'),
    ('categories', 'Categories'),
    ('offers', 'Offers & Promotions'),
    ('pilgrim_combos', 'Yatra Combos'),
    ('testimonials', 'Testimonials'),
    ('gallery', 'Gallery & Banners'),
    ('store_info', 'Store Information'),
    ('analytics', 'Analytics'),
    ('activity_logs', 'Activity Logs'),
]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="dashboard_permissions"
    )

    tab_name = models.CharField(
        max_length=100,
        choices=TAB_CHOICES
    )

    is_enabled = models.BooleanField(default=False)

    class Meta:
        unique_together = ('user', 'tab_name')
        ordering = ['tab_name']

    def __str__(self):
        return f"{self.user.username} - {self.get_tab_name_display()}"


class ActivityLog(models.Model):

    ACTION_CHOICES = [
        ('created', 'Created'),
        ('updated', 'Updated'),
        ('deleted', 'Deleted'),
        ('login', 'Login'),
        ('logout', 'Logout'),
        ('other', 'Other'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='dashboard_activity_logs'
    )

    action = models.CharField(
        max_length=20,
        choices=ACTION_CHOICES,
        default='other'
    )

    module = models.CharField(
        max_length=100
    )

    description = models.TextField()

    timestamp = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ['-timestamp']
        verbose_name = 'Activity Log'
        verbose_name_plural = 'Activity Logs'

    def __str__(self):
        username = self.user.username if self.user else 'Deleted User'
        return f"{username} - {self.get_action_display()} - {self.module}"


class UserProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='dashboard_profile'
    )

    profile_image = models.ImageField(
        upload_to='dashboard/profile_images/',
        blank=True,
        null=True
    )

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} Profile"
