from django.urls import path

from .views import ml_predict_view

app_name = "predictions"

urlpatterns = [
    path("ml-predict/", ml_predict_view, name="ml_predict"),
]
