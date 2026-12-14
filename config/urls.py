from django.urls import path
from portal import views

urlpatterns = [
    path("", views.home, name="home"),
    path("upload/", views.upload, name="upload"),
    path("demo/", views.demo, name="demo"),
    path("datasets/<int:pk>/", views.review, name="review"),
    path("datasets/<int:pk>/edit/", views.edit, name="edit"),
    path("datasets/<int:pk>/rules/", views.rules, name="rules"),
    path("datasets/<int:pk>/export/<str:kind>/", views.export, name="export"),
]
