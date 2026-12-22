from django.contrib import admin
from django.urls import path, include
from cards.views import home

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'),
    path('', include('cards.urls')),
    path('accounts/', include('accounts.urls')),  # ← เพิ่มบรรทัดนี้ตรงที่ 9
]
