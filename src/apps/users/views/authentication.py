
from __future__ import annotations

import logging
from urllib.parse import urlencode, urlsplit

from django.contrib import messages
from django.contrib.auth import login, logout
from django.core.exceptions import ValidationError
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from apps.users.forms import OTPRequestForm, OTPVerifyForm
from apps.users.services.authentication import get_or_create_verified_user
from apps.users.services.otp.service import request_otp, verify_otp


logger = logging.getLogger(__name__)

OTP_EMAIL_SESSION_KEY = "otp_email"
LOGIN_NEXT_SESSION_KEY = "login_next"

AUTHENTICATION_BACKEND = (
    "django.contrib.auth.backends.ModelBackend"
)


def _get_safe_next_url(
    request: HttpRequest,
    value: str | None,
) -> str | None:
    """Valida que la URL de destino sea interna y segura."""

    if not value:
        return None

    if not url_has_allowed_host_and_scheme(
        url=value,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return None

    return value


def _get_authenticated_redirect(
    request: HttpRequest,
    next_url: str | None,
) -> str:
    """Determina el destino permitido para un usuario autenticado."""

    if not next_url:
        return "pages:home"

    path = urlsplit(next_url).path

    if path == "/admin" or path.startswith("/admin/"):
        if not request.user.is_active or not request.user.is_staff:
            return "pages:home"

    return next_url


def _get_verify_context(
    form: OTPVerifyForm,
    email: str,
    next_url: str | None,
) -> dict:
    """Construye el contexto de la plantilla de verificación OTP."""

    return {
        "form": form,
        "email": email,
        "next": next_url or "",
    }


def _redirect_to_login(
    next_url: str | None = None,
) -> HttpResponse:
    """Redirige al login conservando el destino original."""

    login_url = reverse("users:login")

    if next_url:
        query_string = urlencode({"next": next_url})
        login_url = f"{login_url}?{query_string}"

    return redirect(login_url)


@never_cache
@require_http_methods(["GET", "POST"])
def login_view(request: HttpRequest) -> HttpResponse:
    """Solicita un código OTP para acceder a la plataforma."""

    next_url = _get_safe_next_url(
        request,
        request.POST.get("next") or request.GET.get("next"),
    )

    if request.user.is_authenticated:
        request.session.pop(LOGIN_NEXT_SESSION_KEY, None)

        return redirect(
            _get_authenticated_redirect(request, next_url)
        )

    form = OTPRequestForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        email = form.cleaned_data["email"]
        ip_address = (
            request.META.get("HTTP_X_REAL_IP")
            or request.META.get("REMOTE_ADDR", "")
        )

        # Limpia una solicitud OTP anterior.
        request.session.pop(OTP_EMAIL_SESSION_KEY, None)
        request.session.pop(LOGIN_NEXT_SESSION_KEY, None)

        try:
            sent = request_otp(
                email=email,
                ip_address=ip_address,
            )
        except ValidationError:
            sent = False
        except Exception:
            logger.exception(
                "Error inesperado al solicitar el código OTP."
            )
            sent = False

        if not sent:
            messages.error(
                request,
                (
                    "No fue posible procesar tu solicitud. "
                    "Verifica tu conexión e inténtalo nuevamente "
                    "en unos momentos."
                ),
            )

            return render(
                request,
                "users/login.html",
                {
                    "form": form,
                    "next": next_url or "",
                },
                status=503,
            )

        request.session[OTP_EMAIL_SESSION_KEY] = email

        if next_url:
            request.session[LOGIN_NEXT_SESSION_KEY] = next_url

        messages.success(
            request,
            "Hemos enviado un código de verificación a tu correo electrónico.",
        )

        return redirect("users:verify_otp")

    return render(
        request,
        "users/login.html",
        {
            "form": form,
            "next": next_url or "",
        },
    )


@never_cache
@require_http_methods(["GET", "POST"])
def verify_otp_view(request: HttpRequest) -> HttpResponse:
    """Verifica el OTP y autentica al usuario."""

    next_url = _get_safe_next_url(
        request,
        request.session.get(LOGIN_NEXT_SESSION_KEY),
    )

    if request.user.is_authenticated:
        request.session.pop(LOGIN_NEXT_SESSION_KEY, None)

        return redirect(
            _get_authenticated_redirect(request, next_url)
        )

    email = request.session.get(OTP_EMAIL_SESSION_KEY)

    if not email:
        request.session.pop(LOGIN_NEXT_SESSION_KEY, None)

        messages.warning(
            request,
            (
                "Tu solicitud de verificación ha expirado. "
                "Solicita un nuevo código."
            ),
        )

        return _redirect_to_login(next_url)

    form = OTPVerifyForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        code = form.cleaned_data["code"]

        try:
            is_valid = verify_otp(
                email=email,
                code=code,
            )
        except Exception:
            logger.exception(
                "Error al verificar el código OTP."
            )

            form.add_error(
                None,
                (
                    "No fue posible verificar el código en este momento. "
                    "Inténtalo nuevamente."
                ),
            )

            return render(
                request,
                "users/verify_otp.html",
                _get_verify_context(form, email, next_url),
                status=503,
            )

        if not is_valid:
            form.add_error(
                "code",
                (
                    "El código es incorrecto o ha expirado. "
                    "Comprueba el código e inténtalo nuevamente."
                ),
            )

        else:
            try:
                user = get_or_create_verified_user(email)
            except Exception:
                logger.exception(
                    "Error al completar la autenticación OTP."
                )

                request.session.pop(OTP_EMAIL_SESSION_KEY, None)
                request.session.pop(LOGIN_NEXT_SESSION_KEY, None)

                messages.error(
                    request,
                    (
                        "No fue posible completar la autenticación. "
                        "Solicita un nuevo código."
                    ),
                )

                return redirect("users:login")

            if user is None:
                request.session.pop(OTP_EMAIL_SESSION_KEY, None)
                request.session.pop(LOGIN_NEXT_SESSION_KEY, None)

                messages.error(
                    request,
                    "No fue posible acceder a esta cuenta.",
                )

                return redirect("users:login")

            # Finaliza la fase OTP.
            request.session.pop(OTP_EMAIL_SESSION_KEY, None)

            login(
                request,
                user,
                backend=AUTHENTICATION_BACKEND,
            )

            request.session.pop(LOGIN_NEXT_SESSION_KEY, None)

            return redirect(
                _get_authenticated_redirect(request, next_url)
            )

    return render(
        request,
        "users/verify_otp.html",
        _get_verify_context(form, email, next_url),
    )


@never_cache
@require_http_methods(["POST"])
def logout_view(request: HttpRequest) -> HttpResponse:
    """Cierra la sesión del usuario."""

    request.session.pop(OTP_EMAIL_SESSION_KEY, None)
    request.session.pop(LOGIN_NEXT_SESSION_KEY, None)

    logout(request)

    messages.success(
        request,
        "Has cerrado sesión correctamente.",
    )

    return redirect("users:login")
