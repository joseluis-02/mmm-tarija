from __future__ import annotations

import logging
from typing import Any

import boto3

from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend


logger = logging.getLogger(__name__)


class SESBackend(BaseEmailBackend):
    """
    Backend de correo Django utilizando Amazon SES API v2.

    Conserva el contenido MIME generado por Django, incluyendo
    texto plano, HTML y archivos adjuntos.
    """

    def __init__(
        self,
        fail_silently: bool = False,
        **kwargs: Any,
    ) -> None:
        super().__init__(
            fail_silently=fail_silently,
            **kwargs,
        )

        self._client = None

    def open(self) -> bool:
        """Inicializa el cliente de Amazon SES."""

        if self._client is not None:
            return False

        try:
            session = boto3.Session()

            self._client = session.client(
                service_name="sesv2",
                region_name=settings.AWS_SES_REGION or None,
            )

            return True

        except Exception:
            logger.exception(
                "No se pudo inicializar el cliente de Amazon SES."
            )

            if not self.fail_silently:
                raise

            return False

    def close(self) -> None:
        """Cierra el cliente de Amazon SES."""

        if self._client is not None:
            self._client.close()
            self._client = None

    def send_messages(self, email_messages: list) -> int:
        """Envía mensajes MIME mediante Amazon SES."""

        if not email_messages:
            return 0

        if self._client is None:
            self.open()

        if self._client is None:
            return 0

        sent_count = 0

        for email_message in email_messages:
            if not email_message.recipients():
                continue

            try:
                mime_message = email_message.message()

                request = {
                    "Content": {
                        "Raw": {
                            "Data": mime_message.as_bytes(),
                        },
                    },
                }

                configuration_set = (
                    settings.AWS_SES_CONFIGURATION_SET
                )

                if configuration_set:
                    request["ConfigurationSetName"] = (
                        configuration_set
                    )

                self._client.send_email(**request)

                sent_count += 1

            except Exception:
                logger.exception(
                    "Error al enviar un correo mediante Amazon SES."
                )

                if not self.fail_silently:
                    raise

        return sent_count