from django.contrib import messages
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.generic import FormView, TemplateView

from .forms import ComplaintForm, FeedbackForm


class FeedbackContextMixin:
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['active'] = 'contacts'
        return context


class FeedbackView(FeedbackContextMixin, FormView):
    template_name = 'feedback/feedback.html'
    form_class = FeedbackForm
    success_url = reverse_lazy('feedback:thanks')

    def form_valid(self, form):
        messages.success(self.request, f"Thank you, {form.cleaned_data['name']}! We will reply to {form.cleaned_data['email']} soon.")
        return super().form_valid(form)


class ThanksView(FeedbackContextMixin, TemplateView):
    template_name = 'feedback/thanks.html'


class ComplaintView(FeedbackContextMixin, FormView):
    template_name = 'feedback/complaint.html'
    form_class = ComplaintForm

    def form_valid(self, form):
        return render(self.request, 'feedback/complaint_result.html', {
            'data': form.cleaned_data,
            'active': 'contacts',
        })
