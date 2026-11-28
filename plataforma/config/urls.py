from django.urls import path

from vitrines.views import inicio

urlpatterns = [path("", inicio, name="inicio")]
