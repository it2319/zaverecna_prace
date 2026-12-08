"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from QR_WorkTracker.views import home
from django.contrib.auth import views as auth_views
from QR_WorkTracker.views import home, test_page, scan, qr_display, qr_image,manage

urlpatterns = [
    path("", home, name="home"),
    path("test/", test_page, name="test_page"),
    path('admin/', admin.site.urls),
    path('login/', auth_views.LoginView.as_view(template_name='auth/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('S/<str:token>/', scan, name='scan'),
    path('qr/<str:code>/', qr_display, name='qr_display'),
    path('qr/<str:code>/image/', qr_image, name='qr_image'),
    path('manage/', manage, name='manage'),
]
