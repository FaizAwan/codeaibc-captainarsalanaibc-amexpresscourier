from django.contrib import messages
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect, render

from accounts.forms import SignUpForm
from accounts.models import Role


class AMLoginView(LoginView):
    redirect_authenticated_user = True

    def get_success_url(self):
        return self.get_redirect_url() or _dashboard_url_for(self.request.user)


class AMLogoutView(LogoutView):
    next_page = "core:home"


def _dashboard_url_for(user):
    """Map a user's role to the dashboard they are allowed to open."""
    routes = {
        Role.SENDER: "/sender/",
        Role.STAFF: "/staff/",
        Role.RIDER: "/rider/",
        Role.RECEIVER: "/receiver/",
        Role.SUPER_ADMIN: "/admin-panel/",
    }
    return routes.get(user.role, "/sender/")


def signup(request):
    if request.user.is_authenticated:
        return redirect("accounts:dashboard_redirect")
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            from django.contrib.auth import login

            login(request, user, backend="django.contrib.auth.backends.ModelBackend")
            messages.success(request, "Welcome to AM Express! Your sender account is ready.")
            return redirect("accounts:dashboard_redirect")
    else:
        form = SignUpForm()
    return render(request, "accounts/signup.html", {"form": form})


def dashboard_redirect(request):
    """Send the logged-in user to the only dashboard their role may open."""
    if not request.user.is_authenticated:
        return redirect("accounts:login")
    return redirect(_dashboard_url_for(request.user))