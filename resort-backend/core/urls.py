from django.contrib import admin
from django.urls import path, include, re_path
from django.views.generic import TemplateView
from django.conf import settings
from django.views.static import serve
import os

urlpatterns = [
    path('admin/', admin.site.urls),
    # Ye line zaroori hai: 'api/' request ko 'api.urls' file par bhejo
    path('api/', include('api.urls')), 
]

# Static Files Gateway (Ab bina error ke chalega)
urlpatterns += [
    re_path(r'^static/(?P<path>.*)$', serve, {
        'document_root': os.path.join(settings.BASE_DIR, 'static'),
    }),
]

# React App Catch-all
urlpatterns += [re_path(r'^.*$', TemplateView.as_view(template_name='index.html'))]