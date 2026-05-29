from django import forms
from django.contrib.auth.forms import PasswordResetForm, UserCreationForm

from .models import User


class RoleLoginForm(forms.Form):
    role = forms.ChoiceField(
        choices=(
            ('student', 'Student'),
            ('faculty', 'Faculty'),
            ('admin', 'Admin'),
        )
    )
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)

    def __init__(self, *args, role=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.role = role
        if role:
            self.fields['role'].initial = role


class StudentRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("first_name", "last_name", "username", "email", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = "student"
        if commit:
            user.save()
        return user


class FacultyCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    department = forms.CharField(max_length=120, required=False)
    phone_number = forms.CharField(max_length=20, required=False)
    status = forms.CharField(max_length=100, required=False)

    class Meta:
        model = User
        fields = (
            "first_name",
            "last_name",
            "username",
            "email",
            "department",
            "phone_number",
            "status",
            "password1",
            "password2",
        )

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = "faculty"
        user.is_active = True
        if commit:
            user.save()
        return user


class ChatMessageForm(forms.Form):
    message_content = forms.CharField(
        required=False,
        widget=forms.TextInput(
            attrs={
                'placeholder': 'Type a message...',
                'autocomplete': 'off',
            }
        ),
    )
    attachment = forms.FileField(
        required=False,
        widget=forms.ClearableFileInput(
            attrs={
                'accept': 'image/*,video/*,audio/*,.pdf,.doc,.docx,.ppt,.pptx,.xls,.xlsx,.txt',
            }
        ),
    )
    reply_to_id = forms.IntegerField(required=False, widget=forms.HiddenInput())
    forward_message_id = forms.IntegerField(required=False, widget=forms.HiddenInput())

    def clean(self):
        cleaned_data = super().clean()
        content = (cleaned_data.get('message_content') or '').strip()
        attachment = cleaned_data.get('attachment')
        forward_message_id = cleaned_data.get('forward_message_id')
        if not content and not attachment:
            if not forward_message_id:
                raise forms.ValidationError('Enter a message or choose a file.')
        if attachment and attachment.size > 10 * 1024 * 1024:
            raise forms.ValidationError('File size must be 10 MB or smaller.')
        if attachment:
            content_type = (attachment.content_type or '').lower()
            allowed_prefixes = ('image/', 'video/', 'audio/')
            allowed_exact_types = {
                'application/pdf',
                'text/plain',
                'application/msword',
                'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                'application/vnd.ms-powerpoint',
                'application/vnd.openxmlformats-officedocument.presentationml.presentation',
                'application/vnd.ms-excel',
                'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            }
            if content_type and not content_type.startswith(allowed_prefixes) and content_type not in allowed_exact_types:
                raise forms.ValidationError('Only images, videos, audio, PDF, text, Word, Excel, and PowerPoint files are allowed.')
        cleaned_data['message_content'] = content
        return cleaned_data


class PortalPasswordResetForm(PasswordResetForm):
    email = forms.EmailField(widget=forms.EmailInput(attrs={'placeholder': 'Enter your registered email'}))
