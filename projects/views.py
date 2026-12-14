from http import HTTPStatus

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from team_finder.constants import PAGE_SIZE, ProjectStatus

from .forms import ProjectForm
from .models import Project


@method_decorator(ensure_csrf_cookie, name="dispatch")
class ProjectListView(ListView):
    queryset = Project.objects.select_related("owner")
    template_name = "projects/project_list.html"
    context_object_name = "projects"
    paginate_by = PAGE_SIZE


class FavoriteProjectListView(LoginRequiredMixin, ProjectListView):
    template_name = "projects/favorite_projects.html"
    paginate_by = None

    def get_queryset(self):
        return super().get_queryset().filter(interested_users=self.request.user)


@method_decorator(ensure_csrf_cookie, name="dispatch")
class ProjectDetailView(DetailView):
    queryset = Project.objects.select_related("owner").prefetch_related("participants")
    template_name = "projects/project-details.html"
    context_object_name = "project"
    pk_url_kwarg = "project_id"


class ProjectCreateView(LoginRequiredMixin, CreateView):
    template_name = "projects/create-project.html"
    form_class = ProjectForm
    extra_context = {"is_edit": False}

    @transaction.atomic
    def form_valid(self, form):
        form.instance.owner = self.request.user
        response = super().form_valid(form)
        self.object.participants.add(self.request.user)
        return response


class ProjectUpdateView(LoginRequiredMixin, UpdateView):
    template_name = "projects/create-project.html"
    form_class = ProjectForm
    extra_context = {"is_edit": True}
    pk_url_kwarg = "project_id"

    def get_queryset(self):
        return Project.objects.filter(owner=self.request.user)


class ProjectCompleteView(LoginRequiredMixin, View):
    def post(self, request, project_id):
        project = get_object_or_404(Project.objects.select_related("owner"), pk=project_id)
        if project.owner != request.user:
            return JsonResponse(
                {"status": "error", "message": "Завершить проект может только его автор."},
                status=HTTPStatus.FORBIDDEN,
            )
        project.status = ProjectStatus.CLOSED
        updated = Project.objects.filter(
            pk=project_id,
            status=ProjectStatus.OPEN,
        ).update(status=project.status)
        if not updated:
            return JsonResponse(
                {"status": "error", "message": "Проект уже завершён."},
                status=HTTPStatus.CONFLICT,
            )
        return JsonResponse({"status": "ok", "project_status": project.status})


class ProjectParticipationView(LoginRequiredMixin, View):
    def post(self, request, project_id):
        project = get_object_or_404(Project, pk=project_id)
        if project.owner == request.user:
            return JsonResponse(
                {"status": "error", "message": "Автор проекта не может выйти из участников."},
                status=HTTPStatus.FORBIDDEN,
            )

        participants = project.participants
        is_participant = participants.filter(pk=request.user.pk).exists()
        if is_participant:
            participants.remove(request.user)
        else:
            participants.add(request.user)
        return JsonResponse({"status": "ok", "participant": not is_participant})


class ProjectFavoriteView(LoginRequiredMixin, View):
    def post(self, request, project_id):
        project = get_object_or_404(Project, pk=project_id)
        favorites = request.user.favorites
        is_favorite = favorites.contains(project)
        if is_favorite:
            favorites.remove(project)
        else:
            favorites.add(project)
        return JsonResponse({"status": "ok", "favorited": not is_favorite})
