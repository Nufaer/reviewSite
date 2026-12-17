from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import AuditLog, BrandMember, User

admin.site.register(User, UserAdmin)
admin.site.register(BrandMember)
admin.site.register(AuditLog)