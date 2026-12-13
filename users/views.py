from django.contrib.auth import logout
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, PasswordChangeView
from django.db import IntegrityError, transaction
from django.shortcuts import redirect
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from .forms import LoginForm, ProfileEditForm, RegistrationForm
from .models import User


class RegistrationView(CreateView):
    template_name = "users/register.html"
    form_class = RegistrationForm
    success_url = reverse_lazy("users:login")


class SignInView(LoginView):
    template_name = "users/login.html"
    authentication_form = LoginForm

    def get_success_url(self):
        return reverse("projects:list")


class UserListView(ListView):
    model = User
    template_name = "users/participants.html"
    context_object_name = "participants"
    ordering = ("-id",)
    paginate_by = 12
    filter_fields = {
        "owners-of-favorite-projects": "owned_projects__interested_users",
        "owners-of-participating-projects": "owned_projects__participants",
        "interested-in-my-projects": "favorites__owner",
        "participants-of-my-projects": "participated_projects__owner",
    }

    def get_queryset(self):
        users = super().get_queryset()
        self.active_filter = ""
        if not self.request.user.is_authenticated:
            return users

        selected_filter = self.request.GET.get("filter")
        field = self.filter_fields.get(selected_filter)
        if field is None:
            return users

        self.active_filter = selected_filter
        return users.filter(**{field: self.request.user}).distinct()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["active_filter"] = self.active_filter
        context["query_prefix"] = (
            f"filter={self.active_filter}&" if self.active_filter else ""
        )
        return context


class UserDetailView(DetailView):
    template_name = "users/user-details.html"
    context_object_name = "user"
    pk_url_kwarg = "user_id"
    # загружаю проекты и участников заранее для подсчета без доп запросов
    queryset = User.objects.prefetch_related("owned_projects__participants")


class ProfileEditView(LoginRequiredMixin, UpdateView):
    template_name = "users/edit_profile.html"
    form_class = ProfileEditForm

    def get_object(self, queryset=None):
        return self.request.user

    def get_success_url(self):
        return reverse("users:detail", kwargs={"user_id": self.object.pk})

    def form_valid(self, form):
        try:
            with transaction.atomic():
                return super().form_valid(form)
        except IntegrityError:
            form = self.get_form()
            if form.has_error("phone", "duplicate_phone"):
                return self.form_invalid(form)
            raise


class UserPasswordChangeView(PasswordChangeView):
    template_name = "users/change_password.html"

    def get_success_url(self):
        return reverse("users:detail", kwargs={"user_id": self.request.user.pk})


class SignOutView(View):
    http_method_names = ["get"]

    def get(self, request):
        logout(request)
        return redirect("projects:list")
