from django.urls import path

from sites.vitrines.views import inicio

urlpatterns = [path("", inicio, name="inicio")]
