from django.urls import path

from . import views

app_name = "detector"

urlpatterns = [
    path("", views.dashboard_view, name="dashboard"),
    path("upload/", views.upload_detection_view, name="upload_detection"),
    path("result/<int:pk>/", views.result_view, name="result"),
    path("history/", views.history_view, name="history"),
]
