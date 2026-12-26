from __future__ import annotations

from html import escape

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from email.utils import formataddr


def send_otp_email(
    email: str,
    code: str,
) -> bool:
    """Envía el código OTP al correo electrónico."""

    expiration_minutes = settings.OTP_EXPIRATION_SECONDS // 60

    subject = "Tu código de verificación | MMM Tarija"

    text_content = (
        "Hola,\n\n"
        "Hemos recibido una solicitud de verificación "
        "para acceder a la plataforma de MMM Tarija.\n\n"
        f"Tu código de verificación es: {code}\n\n"
        f"Este código tiene una vigencia de "
        f"{expiration_minutes} minutos y solo puede utilizarse una vez.\n\n"
        "Si no solicitaste este código, puedes ignorar "
        "este mensaje.\n\n"
        "Movimiento Misionero Mundial Tarija"
    )

    safe_code = escape(code)

    html_content = f"""
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Código de verificación</title>
    </head>

    <body style="
        margin: 0;
        padding: 30px 15px;
        background-color: #F4F7FB;
        font-family: Arial, Helvetica, sans-serif;
        color: #333333;
    ">

        <table
            role="presentation"
            width="100%"
            cellspacing="0"
            cellpadding="0"
            border="0"
            style="max-width: 480px; margin: 0 auto;"
        >
            <tr>
                <td
                    style="
                        background-color: #FFFFFF;
                        padding: 35px;
                        border-radius: 12px;
                    "
                >

                    <h2 style="
                        margin: 0;
                        color: #0A3C6E;
                        text-align: center;
                        font-size: 22px;
                    ">
                        MMM Tarija
                    </h2>

                    <p style="
                        margin: 10px 0 0;
                        color: #7B8794;
                        text-align: center;
                        font-size: 13px;
                    ">
                        Movimiento Misionero Mundial
                    </p>

                    <h3 style="
                        margin-top: 30px;
                        text-align: center;
                        color: #333333;
                        font-size: 19px;
                    ">
                        Código de verificación
                    </h3>

                    <p style="
                        font-size: 14px;
                        line-height: 1.6;
                    ">
                        Hemos recibido una solicitud de verificación
                        para acceder a nuestra plataforma.
                    </p>

                    <table
                        role="presentation"
                        width="100%"
                        cellspacing="0"
                        cellpadding="0"
                        border="0"
                        style="
                            margin: 25px 0;
                            background-color: #F4F7FB;
                            border-radius: 8px;
                        "
                    >
                        <tr>
                            <td style="
                                padding: 25px 10px;
                                text-align: center;
                            ">
                                <span style="
                                    font-size: 32px;
                                    font-weight: bold;
                                    letter-spacing: 8px;
                                    color: #0A3C6E;
                                ">
                                    {safe_code}
                                </span>
                            </td>
                        </tr>
                    </table>

                    <p style="
                        font-size: 14px;
                        line-height: 1.6;
                    ">
                        Este código tiene una vigencia de
                        <strong>{expiration_minutes} minutos</strong>
                        y solo puede utilizarse una vez.
                    </p>

                    <p style="
                        font-size: 14px;
                        line-height: 1.6;
                    ">
                        Si no solicitaste este código, puedes
                        ignorar este mensaje.
                    </p>

                    <hr style="
                        margin: 25px 0;
                        border: none;
                        border-top: 1px solid #D7E1EC;
                    ">

                    <p style="
                        margin: 0;
                        text-align: center;
                        font-size: 12px;
                        color: #7B8794;
                    ">
                        Movimiento Misionero Mundial Tarija
                    </p>

                    <p style="
                        margin: 6px 0 0;
                        text-align: center;
                        font-size: 11px;
                        color: #9CA3AF;
                    ">
                        Bolivia
                    </p>

                </td>
            </tr>
        </table>

    </body>
    </html>
    """

    sender = formataddr(
        (
            settings.EMAIL_SENDER_NAME,
            settings.DEFAULT_FROM_EMAIL,
        )
    )

    message = EmailMultiAlternatives(
        subject=subject,
        body=text_content,
        from_email=sender,
        to=[email],
    )

    message.attach_alternative(
        html_content,
        "text/html",
    )

    return message.send(fail_silently=False) == 1