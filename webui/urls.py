from django.urls import path
from .views import upload_view, download_excel

urlpatterns = [

    path("", upload_view, name="upload"),

    path("download/", download_excel, name="download_excel"),

]

