from django.urls import path
from .views import DashboardView, TeamManagementView, ActivityCreateView, CustomerCreateView, HelpView

urlpatterns = [
    path('', DashboardView.as_view(), name='dashboard'),
    path('team/', TeamManagementView.as_view(), name='team_management'),
    path('activity/add/', ActivityCreateView.as_view(), name='activity_add'),
    path('customer/add/', CustomerCreateView.as_view(), name='customer_add'),
    path('help/', HelpView.as_view(), name='help'),
]
