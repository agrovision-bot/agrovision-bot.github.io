# -*- coding: utf-8 -*-
"""AgroVision Bot - URL konfiqurasiyası."""
from django.contrib import admin
from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    # API
    path("api/results/", views.api_results, name="api_results"),
    path("api/results/latest/", views.api_latest, name="api_latest"),
    path("api/results/add/", views.api_add_result, name="api_add_result"),
    path("api/command/", views.api_get_command, name="api_get_command"),
    path("api/command/set/", views.api_set_command, name="api_set_command"),
    # Admin
    path("admin/", admin.site.urls),
]
