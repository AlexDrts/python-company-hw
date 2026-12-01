from django import forms
from django.core.validators import RegexValidator


class FeedbackForm(forms.Form):
    TOPICS = [
        ('project', 'New project'),
        ('support', 'Support'),
        ('career', 'Career'),
        ('other', 'Other'),
    ]

    name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'placeholder': 'Your name'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'placeholder': 'you@example.com'}))
    topic = forms.ChoiceField(choices=TOPICS)
    message = forms.CharField(
        min_length=10,
        widget=forms.Textarea(attrs={'rows': 5, 'placeholder': 'Tell us about your question or project'}),
    )


letters_only = RegexValidator(r'^[^\W\d_]+$', 'Only letters are allowed.')
phone_format = RegexValidator(r'^\+?\d{10,15}$', 'Enter a valid phone number, e.g. +380501234567.')


class ComplaintForm(forms.Form):
    first_name = forms.CharField(
        label='First name',
        max_length=50,
        validators=[letters_only],
        widget=forms.TextInput(attrs={'placeholder': 'John'}),
    )
    last_name = forms.CharField(
        label='Last name',
        max_length=50,
        validators=[letters_only],
        widget=forms.TextInput(attrs={'placeholder': 'Smith'}),
    )
    phone = forms.CharField(
        label='Contact phone',
        max_length=16,
        validators=[phone_format],
        widget=forms.TextInput(attrs={'placeholder': '+380501234567'}),
    )
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={'placeholder': 'you@example.com'}),
    )
    product = forms.CharField(
        label='Product name',
        max_length=150,
        widget=forms.TextInput(attrs={'placeholder': 'Product or service'}),
    )
    purchase_date = forms.DateField(
        label='Purchase date',
        widget=forms.DateInput(attrs={'type': 'date'}),
    )
    problem = forms.CharField(
        label='Problem description',
        widget=forms.Textarea(attrs={'rows': 5, 'placeholder': 'Describe the problem'}),
    )
