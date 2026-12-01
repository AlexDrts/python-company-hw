from datetime import date, datetime

from django.contrib import messages
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.utils import dateformat, timezone
from django.utils.text import capfirst
from django.views.generic import TemplateView

from .forms import ClientForm, DepartmentForm, EmployeeForm, NewsPostForm, ProjectForm

ENTITIES = {
    'departments': {
        'title': 'Departments',
        'single': 'department',
        'form': DepartmentForm,
        'columns': ['name', 'phone', 'created_at'],
        'related': [],
    },
    'employees': {
        'title': 'Employees',
        'single': 'employee',
        'form': EmployeeForm,
        'columns': ['first_name', 'last_name', 'position', 'email', 'department'],
        'related': ['department'],
    },
    'clients': {
        'title': 'Clients',
        'single': 'client',
        'form': ClientForm,
        'columns': ['name', 'industry', 'email', 'website'],
        'related': [],
    },
    'projects': {
        'title': 'Projects',
        'single': 'project',
        'form': ProjectForm,
        'columns': ['title', 'client', 'start_date', 'is_finished'],
        'related': ['client'],
    },
    'news': {
        'title': 'News',
        'single': 'news post',
        'form': NewsPostForm,
        'columns': ['title', 'category', 'published_at', 'is_published'],
        'related': [],
    },
}


def display_value(obj, name):
    field = obj._meta.get_field(name)
    if field.choices:
        return getattr(obj, f'get_{name}_display')()
    value = getattr(obj, name)
    if value is None or value == '':
        return '—'
    if isinstance(value, bool):
        return 'Yes' if value else 'No'
    if isinstance(value, datetime):
        return dateformat.format(timezone.localtime(value), 'd.m.Y H:i')
    if isinstance(value, date):
        return dateformat.format(value, 'd.m.Y')
    return str(value)


class DashboardView(TemplateView):
    template_name = 'dashboard/dashboard.html'

    def dispatch(self, request, *args, **kwargs):
        self.entity_key = kwargs.get('entity', next(iter(ENTITIES)))
        if self.entity_key not in ENTITIES:
            raise Http404
        self.entity = ENTITIES[self.entity_key]
        self.form_class = self.entity['form']
        self.model = self.form_class._meta.model
        return super().dispatch(request, *args, **kwargs)

    def page_url(self):
        return reverse('dashboard:entity', args=[self.entity_key])

    def get(self, request, *args, **kwargs):
        instance = None
        if request.GET.get('edit'):
            instance = get_object_or_404(self.model, pk=request.GET['edit'])
        form = self.form_class(instance=instance)
        return self.render_to_response(self.get_context_data(form=form, instance=instance))

    def post(self, request, *args, **kwargs):
        single = capfirst(self.entity['single'])

        if request.POST.get('action') == 'delete':
            obj = get_object_or_404(self.model, pk=request.POST.get('pk'))
            name = str(obj)
            obj.delete()
            messages.success(request, f'{single} "{name}" was deleted.')
            return redirect(self.page_url())

        instance = None
        if request.POST.get('pk'):
            instance = get_object_or_404(self.model, pk=request.POST['pk'])
        form = self.form_class(request.POST, instance=instance)
        if form.is_valid():
            obj = form.save()
            action = 'updated' if instance else 'added'
            messages.success(request, f'{single} "{obj}" was {action}.')
            return redirect(self.page_url())
        return self.render_to_response(self.get_context_data(form=form, instance=instance))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        columns = self.entity['columns']
        queryset = self.model.objects.select_related(*self.entity['related']).order_by('-pk')
        context.update({
            'entity': self.entity,
            'page_url': self.page_url(),
            'tabs': [
                {
                    'title': data['title'],
                    'count': data['form']._meta.model.objects.count(),
                    'url': reverse('dashboard:entity', args=[key]),
                    'active': key == self.entity_key,
                }
                for key, data in ENTITIES.items()
            ],
            'headers': [capfirst(self.model._meta.get_field(name).verbose_name) for name in columns],
            'rows': [
                {
                    'pk': obj.pk,
                    'label': str(obj),
                    'cells': [display_value(obj, name) for name in columns],
                }
                for obj in queryset
            ],
        })
        return context
