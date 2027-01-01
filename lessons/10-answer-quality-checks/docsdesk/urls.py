from django.urls import path

from . import views

urlpatterns = [
    path("documents/", views.upload_document, name="upload_document"),
    path("questions/", views.unanswered_questions, name="unanswered_questions"),
    path("ask/", views.ask, name="ask"),
    path("widget/<str:key>/ask/", views.widget_ask, name="widget_ask"),
]
