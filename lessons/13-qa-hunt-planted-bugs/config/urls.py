from django.contrib import admin
from django.urls import include, path

from docsdesk.views import widget_js

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("docsdesk.urls")),
    path("widget.js", widget_js, name="widget_js"),
]
