import re

from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import transaction
from django.contrib.auth.forms import PasswordResetForm, SetPasswordForm

from .models import UserDetails


class RegisterForm(forms.Form):
    username = forms.CharField(max_length=100)
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)
    confirm_password = forms.CharField(widget=forms.PasswordInput)
    date_of_birth = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    contact_number = forms.CharField(max_length=10)

    def clean_username(self):
        username = self.cleaned_data.get('username', '').strip()
        if not re.match(r'^[A-Za-z ]+$', username):
            raise ValidationError("Name should contain only alphabets")
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip()
        if not re.match(r'^[^ ]+@[^ ]+\.[a-z]{2,}$', email):
            raise ValidationError("Enter valid email")
        if User.objects.filter(username=email).exists() or User.objects.filter(email=email).exists():
            raise ValidationError("Email already registered")
        return email

    def clean_contact_number(self):
        contact = self.cleaned_data.get('contact_number', '').strip()
        if not re.match(r'^[0-9]{10}$', contact):
            raise ValidationError("Enter valid 10 digit number")
        return contact

    def clean_password(self):
        password = self.cleaned_data.get('password', '')
        if len(password) < 8:
            raise ValidationError("Password must be at least 8 characters")
        if not re.search(r'[A-Z]', password):
            raise ValidationError("Must contain at least 1 capital letter")
        if not re.search(r'[0-9]', password):
            raise ValidationError("Must contain at least 1 number")
        if not re.search(r'[!@#$%^&*]', password):
            raise ValidationError("Must contain at least 1 special character")
        return password

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get('password') != cleaned_data.get('confirm_password'):
            raise ValidationError("Passwords do not match")
        return cleaned_data

    def save(self):
        data = self.cleaned_data
        with transaction.atomic():
            user = User.objects.create_user(
                username=data['email'],
                email=data['email'],
                first_name=data['username'],
                password=data['password'],
            )
            UserDetails.objects.create(
                user=user,
                date_of_birth=data['date_of_birth'],
                contact_number=data['contact_number'],
            )
        return user


class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'email']


class CustomPasswordResetForm(PasswordResetForm):
    email = forms.EmailField(
        max_length=254,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Enter your email'}),
        label="Email"
    )

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if not User.objects.filter(email=email).exists():
            raise ValidationError("No account found with this email address.")
        return email


class CustomSetPasswordForm(SetPasswordForm):
    new_password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        label="New Password"
    )
    new_password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        label="Confirm New Password"
    )

    def clean_new_password1(self):
        password = self.cleaned_data.get('new_password1')
        if len(password) < 8:
            raise ValidationError("Password must be at least 8 characters")
        if not re.search(r'[A-Z]', password):
            raise ValidationError("Must contain at least 1 capital letter")
        if not re.search(r'[0-9]', password):
            raise ValidationError("Must contain at least 1 number")
        if not re.search(r'[!@#$%^&*]', password):
            raise ValidationError("Must contain at least 1 special character")
        return password
