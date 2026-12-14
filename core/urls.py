from django.urls import path

from core import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("features/", views.features, name="features"),
    path("services/", views.services, name="services"),
    path("pricing/", views.pricing, name="pricing"),
    path("contact/", views.contact, name="contact"),
    path("subscription/", views.subscription, name="subscription"),
    path("admin-panel/", views.admin_dashboard, name="admin_dashboard"),
    path("admin-panel/payments/<int:pk>/approve/", views.approve_payment, name="approve_payment"),
    path("admin-panel/payments/<int:pk>/reject/", views.reject_payment, name="reject_payment"),
    path("admin-panel/tenants/<int:pk>/toggle/", views.toggle_tenant, name="toggle_tenant"),
]