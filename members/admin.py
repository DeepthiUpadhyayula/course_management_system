from django.contrib import admin
from .models import User, Course, Enrollment, Transaction
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    fieldsets = BaseUserAdmin.fieldsets + (("Role", {"fields": ("role",)}),)

admin.site.register(Course)
admin.site.register(Enrollment)
admin.site.register(Transaction)