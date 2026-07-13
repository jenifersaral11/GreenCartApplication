from django.contrib import admin
from django.urls import path, include
from accounts.views import home

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'),
    path('accounts/', include('accounts.urls')),
    path('marketplace/', include('marketplace.urls')),
]

# Remove media URL pattern since we're not using file uploads
# urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)