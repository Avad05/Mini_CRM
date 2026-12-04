from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Sum
from django.shortcuts import redirect, render
from django.views.generic import CreateView, DeleteView, ListView, UpdateView
from .models import Deal, Lead
from django.urls import reverse_lazy
from .forms import LeadForm


# ------------ Accounts


def signup(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    form = UserCreationForm(request.POST or None)
    for field in form.fields.values():
        field.widget.attrs["class"] = "form-control"

    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Welcome! Your account is ready.")
        return redirect("dashboard")

    return render(request, "registration/signup.html", {"form": form})


class OwnedMixin(LoginRequiredMixin):
    """Only let users see and change their own records."""

    def get_queryset(self):
        return super().get_queryset().filter(owner=self.request.user)


class SetOwnerMixin:
    """Save new records under the logged-in user."""

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


# --- Dashboard


@login_required
def dashboard(request):
    leads = Lead.objects.filter(owner=request.user)
    deals = Deal.objects.filter(owner=request.user)

    per_stage = {
        row["stage"]: row
        for row in deals.values("stage").annotate(count=Count("id"), total=Sum("value"))
    }
    stages = []
    for key, label in Deal.STAGES:
        row = per_stage.get(key, {})
        stages.append(
            {"label": label, "count": row.get("count", 0), "total": row.get("total") or 0}
        )

    context = {
        "lead_count": leads.count(),
        "new_leads": leads.filter(status="new").count(),
        "open_deals": deals.exclude(stage__in=["won", "lost"]).count(),
        "won_value": deals.filter(stage="won").aggregate(total=Sum("value"))["total"] or 0,
        "stages": stages,
        "recent_leads": leads.order_by("-created_at")[:5],
    }
    return render(request, "crm/dashboard.html", context)

class LeadListView(OwnedMixin, ListView):
    model = Lead

    def get_queryset(self):
        leads = super().get_queryset().order_by("-created_at")
        q = self.request.GET.get("q", "").strip()
        status = self.request.GET.get("status", "")
        if q:
            leads = leads.filter(
                Q(name__icontains=q) | Q(company__icontains=q) | Q(email__icontains=q)
            )
        if status:
            leads = leads.filter(status=status)
        return leads

    def get_template_names(self):
        # HTMX live search asks for just the table rows, not the whole page.
        if self.request.headers.get("HX-Request"):
            return ["crm/_lead_rows.html"]
        return ["crm/lead_list.html"]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["statuses"] = Lead.STATUS
        context["q"] = self.request.GET.get("q", "")
        context["status"] = self.request.GET.get("status", "")
        return context


class LeadCreateView(LoginRequiredMixin, SetOwnerMixin, CreateView):
    model = Lead
    form_class = LeadForm
    template_name = "crm/form.html"
    success_url = reverse_lazy("lead_list")
    extra_context = {"form_title": "lead", "cancel_url": reverse_lazy("lead_list")}


class LeadUpdateView(OwnedMixin, UpdateView):
    model = Lead
    form_class = LeadForm
    template_name = "crm/form.html"
    success_url = reverse_lazy("lead_list")
    extra_context = {"form_title": "lead", "cancel_url": reverse_lazy("lead_list")}


class LeadDeleteView(OwnedMixin, DeleteView):
    model = Lead
    template_name = "crm/confirm_delete.html"
    success_url = reverse_lazy("lead_list")
    extra_context = {"cancel_url": reverse_lazy("lead_list")}
