from django.urls import path

from . import views


app_name = "users"

urlpatterns = [
    path("register/", views.RegistrationView.as_view(), name="register"),
    path("login/", views.SignInView.as_view(), name="login"),
    path("logout/", views.SignOutView.as_view(), name="logout"),
    path("list/", views.UserListView.as_view(), name="list"),
    path("edit-profile/", views.ProfileEditView.as_view(), name="edit_profile"),
    path(
        "change-password/",
        views.UserPasswordChangeView.as_view(),
        name="change_password",
    ),
    path("<int:user_id>/", views.UserDetailView.as_view(), name="detail"),
]
