from django import forms
from django.core.validators import RegexValidator

from .storage import authenticate, user_exists

login_format = RegexValidator(r'^[\w.@+-]+$', 'Use only letters, digits and @ . + - _ characters.')


class RegisterForm(forms.Form):
    username = forms.CharField(
        label='Login',
        min_length=3,
        max_length=30,
        validators=[login_format],
        widget=forms.TextInput(attrs={'placeholder': 'john_smith', 'autocomplete': 'username'}),
    )
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={'placeholder': 'you@example.com', 'autocomplete': 'email'}),
    )
    password = forms.CharField(
        label='Password',
        min_length=6,
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
    )
    password_confirm = forms.CharField(
        label='Confirm password',
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
    )

    def clean_username(self):
        username = self.cleaned_data['username']
        if user_exists(username):
            raise forms.ValidationError('This login is already taken.')
        return username

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password_confirm = cleaned_data.get('password_confirm')
        if password and password_confirm and password != password_confirm:
            self.add_error('password_confirm', 'Passwords do not match.')
        return cleaned_data


class LoginForm(forms.Form):
    username = forms.CharField(
        label='Login',
        widget=forms.TextInput(attrs={'placeholder': 'john_smith', 'autocomplete': 'username'}),
    )
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={'autocomplete': 'current-password'}),
    )

    def clean(self):
        cleaned_data = super().clean()
        username = cleaned_data.get('username')
        password = cleaned_data.get('password')
        if username and password and not authenticate(username, password):
            raise forms.ValidationError('Invalid login or password.')
        return cleaned_data
