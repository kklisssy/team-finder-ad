from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from .forms import ProjectForm
from .models import Project


@method_decorator(ensure_csrf_cookie, name="dispatch")
class ProjectListView(ListView):
    queryset = Project.objects.select_related("owner")
    template_name = "projects/project_list.html"
    context_object_name = "projects"
    ordering = ("-created_at", "-pk")
    paginate_by = 12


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

    def get_queryset(self):
        return Project.objects.filter(owner=self.request.user)


class ProjectCompleteView(LoginRequiredMixin, View):
    def post(self, request, pk):
        project = get_object_or_404(Project, pk=pk)
        if project.owner_id != request.user.pk:
            return JsonResponse({"status": "error"}, status=403)
        updated = Project.objects.filter(pk=project.pk, status="open").update(
            status="closed"
        )
        if not updated:
            return JsonResponse({"status": "error"}, status=409)
        return JsonResponse({"status": "ok", "project_status": "closed"})


class ProjectParticipationView(LoginRequiredMixin, View):
    @transaction.atomic
    def post(self, request, pk):
        project = get_object_or_404(Project.objects.select_for_update(), pk=pk)
        if project.owner_id == request.user.pk:
            return JsonResponse({"status": "error"}, status=403)

        participants = project.participants
        is_participant = participants.filter(pk=request.user.pk).exists()
        if is_participant:
            participants.remove(request.user)
        else:
            participants.add(request.user)
        return JsonResponse({"status": "ok", "participant": not is_participant})


class ProjectFavoriteView(LoginRequiredMixin, View):
    @transaction.atomic
    def post(self, request, pk):
        project = get_object_or_404(Project.objects.select_for_update(), pk=pk)
        favorites = request.user.favorites
        is_favorite = favorites.filter(pk=project.pk).exists()
        if is_favorite:
            favorites.remove(project)
        else:
            favorites.add(project)
        return JsonResponse({"status": "ok", "favorited": not is_favorite})
