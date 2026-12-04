from django import forms

from .models import Deal, Lead


class BootstrapMixin:
    """Give every field Bootstrap's input styling."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field.widget, forms.Select):
                field.widget.attrs["class"] = "form-select"
            else:
                field.widget.attrs["class"] = "form-control"


class LeadForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Lead
        fields = ["name", "email", "phone", "company", "status"]

class DealForm(BootstrapMixin, forms.ModelForm):
    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        # Only offer the logged-in user's own leads in the dropdown.
        if user is not None:
            self.fields["lead"].queryset = Lead.objects.filter(owner=user)

    class Meta:
        model = Deal
        fields = ["title", "value", "stage", "lead"]