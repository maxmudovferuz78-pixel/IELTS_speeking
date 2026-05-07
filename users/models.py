# from django.contrib.auth.models import AbstractUser
# from django.db import models


# class CustomUser(AbstractUser):
#     PLAN_FREE = 'free'
#     PLAN_PRO = 'pro'
#     PLAN_CHOICES = [
#         (PLAN_FREE, 'Free'),
#         (PLAN_PRO, 'Pro'),
#     ]
#
#     email = models.EmailField(unique=True)
#     avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
#     plan = models.CharField(max_length=10, choices=PLAN_CHOICES, default=PLAN_FREE)
#     daily_limit = models.PositiveIntegerField(default=3)
#     is_email_verified = models.BooleanField(default=False)
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)
#
#     USERNAME_FIELD = 'email'
#     REQUIRED_FIELDS = ['username']
#
#     class Meta:
#         # verbose_name = 'User'
#         verbose_name_plural = 'Users'
#         ordering = ['-created_at']
#
#     def __str__(self):
#         return self.email
#
#     @property
#     def full_name(self):
#         return f"{self.first_name} {self.last_name}".strip() or self.email
#
#     @property
#     def is_pro(self):
#         return self.plan == self.PLAN_PRO
#
#     def get_today_usage(self):
#         from django.utils import timezone
#         from apps.speaking.models import SpeakingSession
#         today = timezone.now().date()
#         return SpeakingSession.objects.filter(
#             user=self,
#             created_at__date=today
#         ).count()
#
#     def can_analyze(self):
#         if self.is_pro:
#             return True
#         return self.get_today_usage() < self.daily_limit

from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    PLAN_FREE = 'free'
    PLAN_PRO = 'pro'
    PLAN_CHOICES = [
        (PLAN_FREE, 'Free'),
        (PLAN_PRO, 'Pro'),
    ]

    # Emailni asosiy kirish maydoni qilamiz
    email = models.EmailField(unique=True)
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    plan = models.CharField(max_length=10, choices=PLAN_CHOICES, default=PLAN_FREE)
    daily_limit = models.PositiveIntegerField(default=3)
    is_email_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Kirishda username emas, email so'ralishi uchun
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username'] # 'email' bu yerda bo'lmasligi kerak

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-created_at']

    def __str__(self):
        return self.email

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip() or self.email

    @property
    def is_pro(self):
        return self.plan == self.PLAN_PRO

    def get_today_usage(self):
        from django.utils import timezone
        # Circular import xatosini oldini olish uchun importni ichkarida qilamiz
        try:
            from speaking import SpeakingSession
            today = timezone.now().date()
            return SpeakingSession.objects.filter(
                user=self,
                created_at__date=today
            ).count()
        except ImportError:
            return 0

    def can_analyze(self):
        if self.is_pro:
            return True
        return self.get_today_usage() < self.daily_limit