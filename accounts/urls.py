from django.contrib.auth import views as auth_views
from django.urls import path

from accounts import views
from accounts.forms import LoginForm

app_name = "accounts"

urlpatterns = [
    path(
        "login/",
        views.AMLoginView.as_view(authentication_form=LoginForm, template_name="accounts/login.html"),
        name="login",
    ),
    path("logout/", views.AMLogoutView.as_view(), name="logout"),
    path("signup/", views.signup, name="signup"),
    path("dashboard/", views.dashboard_redirect, name="dashboard_redirect"),
    path(
        "password-reset/",
        auth_views.PasswordResetView.as_view(template_name="accounts/login.html"),
        name="password_reset",
    ),
]