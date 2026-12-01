from django.urls import path

from .views import ComplaintView, FeedbackView, ThanksView

app_name = 'feedback'

urlpatterns = [
    path('', FeedbackView.as_view(), name='form'),
    path('thanks/', ThanksView.as_view(), name='thanks'),
    path('complaint/', ComplaintView.as_view(), name='complaint'),
]
