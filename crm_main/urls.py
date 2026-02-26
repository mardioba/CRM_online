from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect

urlpatterns = [
    path('admin/', admin.site.urls),
    # Accounts logic could be in its own app, but included here directly for brevity using django auth
    path('accounts/', include('django.contrib.auth.urls')),
    path('app/', include('core.urls')),
    path('', lambda request: redirect('dashboard'), name='root_redirect'),
]
