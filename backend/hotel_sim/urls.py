from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('apps.accounts.urls')),
    path('api/classroom/', include('apps.classroom.urls')),
    path('api/simulation/', include('apps.simulation.urls')),
    path('api/decision/', include('apps.decision.urls')),
    path('api/scoring/', include('apps.scoring.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
