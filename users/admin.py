from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Message, MessageAttachment, MessageReaction, User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'role', 'department', 'status', 'is_active', 'is_staff', 'is_blocked')
    list_filter = ('role', 'is_active', 'is_staff', 'is_blocked', 'department')
    fieldsets = UserAdmin.fieldsets + (
        ('Portal Details', {'fields': ('role', 'status', 'profile_pic', 'phone_number', 'department', 'last_seen', 'is_blocked')}),
    )


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('sender', 'receiver', 'message_type', 'delivery_status', 'timestamp')
    list_filter = ('message_type', 'delivery_status', 'is_encrypted')
    search_fields = ('sender__username', 'receiver__username', 'content')


@admin.register(MessageAttachment)
class MessageAttachmentAdmin(admin.ModelAdmin):
    list_display = ('file_name', 'message', 'file_type', 'uploaded_at')


@admin.register(MessageReaction)
class MessageReactionAdmin(admin.ModelAdmin):
    list_display = ('message', 'user', 'emoji', 'created_at')
