from django import forms

from sections.models import Client, Department, Employee, NewsPost, Project

DATE_WIDGET = forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')
TEXT_WIDGET = forms.Textarea(attrs={'rows': 3})


class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['name', 'description', 'phone', 'created_at']
        widgets = {'description': TEXT_WIDGET, 'created_at': DATE_WIDGET}


class EmployeeForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = ['first_name', 'last_name', 'position', 'email', 'department']


class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = ['name', 'industry', 'email', 'website']


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['title', 'description', 'start_date', 'is_finished', 'client']
        widgets = {'description': TEXT_WIDGET, 'start_date': DATE_WIDGET}


class NewsPostForm(forms.ModelForm):
    class Meta:
        model = NewsPost
        fields = ['title', 'text', 'category', 'is_published']
        widgets = {'text': TEXT_WIDGET}
