from __future__ import annotations

from django import forms
from django.core.validators import RegexValidator


INPUT_CLASS = (
    "block w-full rounded-lg border border-[#D7E1EC] "
    "bg-white px-4 py-3 text-sm text-[#333333] "
    "outline-none transition "
    "placeholder:text-[#A0AAB7] "
    "focus:border-[#1783C1] "
    "focus:ring-4 focus:ring-[#1783C1]/10"
)


OTP_INPUT_CLASS = (
    "block w-full rounded-lg border border-[#D7E1EC] "
    "bg-white px-4 py-3.5 text-center "
    "font-[Manrope] text-2xl font-bold tracking-[0.45em] "
    "text-[#0A3C6E] outline-none transition "
    "placeholder:text-[#C5CED8] "
    "focus:border-[#1783C1] "
    "focus:ring-4 focus:ring-[#1783C1]/10"
)


class OTPRequestForm(forms.Form):
    """Formulario para solicitar un código de verificación."""

    email = forms.EmailField(
        max_length=254,
        label="Correo electrónico",
        error_messages={
            "required": "Ingresa tu correo electrónico.",
            "invalid": "Ingresa un correo electrónico válido.",
            "max_length": "El correo electrónico es demasiado largo.",
        },
        widget=forms.EmailInput(
            attrs={
                "class": INPUT_CLASS,
                "placeholder": "correo@ejemplo.com",
                "autocomplete": "email",
                "autocapitalize": "none",
                "spellcheck": "false",
                "inputmode": "email",
                "maxlength": "254",
                "required": True,
                "autofocus": True,
            }
        ),
    )

    def clean_email(self) -> str:
        """Normaliza el correo electrónico."""

        return self.cleaned_data["email"].strip().casefold()


class OTPVerifyForm(forms.Form):
    """Formulario para verificar un código OTP."""

    code = forms.CharField(
        min_length=6,
        max_length=6,
        label="Código de verificación",
        strip=True,
        validators=[
            RegexValidator(
                regex=r"\A[0-9]{6}\Z",
                message="El código debe contener exactamente 6 números.",
            )
        ],
        error_messages={
            "required": "Ingresa el código de verificación.",
            "min_length": "El código debe contener 6 números.",
            "max_length": "El código debe contener 6 números.",
        },
        widget=forms.TextInput(
            attrs={
                "class": OTP_INPUT_CLASS,
                "id": "id_code",
                "type": "text",
                "placeholder": "000000",
                "autocomplete": "one-time-code",
                "inputmode": "numeric",
                "pattern": "[0-9]{6}",
                "maxlength": "6",
                "minlength": "6",
                "required": True,
                "autofocus": True,
                "spellcheck": "false",
                "autocapitalize": "off",
                "aria-label": "Código de verificación de seis dígitos",
            }
        ),
    )

    def clean_code(self) -> str:
        """Normaliza el código OTP."""

        return self.cleaned_data["code"]