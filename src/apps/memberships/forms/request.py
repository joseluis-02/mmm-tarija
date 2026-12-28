
from __future__ import annotations

from django import forms

from apps.churches.models import Church
from apps.memberships.selectors import get_current_membership


class MembershipRequestForm(forms.Form):
    church = forms.ModelChoiceField(
        queryset=Church.objects.none(),
        label="Iglesia",
        empty_label="Selecciona una iglesia",
        widget=forms.Select(
            attrs={
                "class": (
                    "w-full rounded-lg border border-gray-300 "
                    "px-4 py-3 focus:border-blue-600 "
                    "focus:outline-none focus:ring-2 "
                    "focus:ring-blue-100"
                ),
            }
        ),
    )

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)

        self.user = user

        self.fields["church"].queryset = (
            Church.objects.filter(
                is_active=True,
            )
            .select_related("parent")
            .order_by("name")
        )

        self.fields["church"].label_from_instance = (
            lambda church: (
                f"{church.name} "
                f"({church.get_church_type_display()})"
            )
        )

    def clean(self):
        cleaned_data = super().clean()

        if not self.user.is_email_verified:
            raise forms.ValidationError(
                "Debes verificar tu correo electrónico "
                "antes de solicitar una membresía."
            )

        current_membership = get_current_membership(
            self.user.pk,
        )

        if current_membership:
            raise forms.ValidationError(
                "Ya tienes una solicitud o membresía vigente."
            )

        return cleaned_data
