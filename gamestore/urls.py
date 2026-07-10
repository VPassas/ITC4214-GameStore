"""
URL configuration for gamestore project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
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
from django.urls import path, include, re_path
from django.conf import settings
from django.views.static import serve

urlpatterns = [
    path('admin/', admin.site.urls), # Django's built in admin panel which only the owner can access
    path('accounts/', include('accounts.urls')),  # register/login/logout/profile/dashboard
    path('pages/', include('pages.urls')),  # about/contact/faq
    path('', include('store.urls')),  # the store (catalogue, cart, checkout, panel)
]

# this serves uploaded game images (media). We use serve() rather than the static() helper, 
# because that only works when DEBUG=True, while serve works in production too
urlpatterns += [
    re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}),
]
