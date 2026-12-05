from django.shortcuts import redirect
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views import View
from django.views.generic import FormView

from .auth import get_username, log_in, log_out
from .forms import LoginForm, RegisterForm
from .storage import create_user


class GuestOnlyMixin:
    def dispatch(self, request, *args, **kwargs):
        if get_username(request):
            return redirect('sections:home')
        return super().dispatch(request, *args, **kwargs)

    def get_next_url(self):
        next_url = self.request.POST.get('next') or self.request.GET.get('next')
        if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={self.request.get_host()}):
            return next_url
        return reverse('sections:home')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['next'] = self.request.POST.get('next') or self.request.GET.get('next', '')
        return context


class RegisterView(GuestOnlyMixin, FormView):
    template_name = 'accounts/register.html'
    form_class = RegisterForm

    def form_valid(self, form):
        data = form.cleaned_data
        create_user(data['username'], data['email'], data['password'])
        log_in(self.request, data['username'])
        return redirect(self.get_next_url())


class LoginView(GuestOnlyMixin, FormView):
    template_name = 'accounts/login.html'
    form_class = LoginForm

    def form_valid(self, form):
        log_in(self.request, form.cleaned_data['username'])
        return redirect(self.get_next_url())


class LogoutView(View):
    http_method_names = ['post']

    def post(self, request, *args, **kwargs):
        log_out(request)
        return redirect('accounts:login')
