"""Modelo de Cliente con encapsulación y validaciones estrictas."""

import re

from .entidad_base import EntidadBase
from .excepciones import DatoInvalidoError

_EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class Cliente(EntidadBase):
    """Representa un cliente de Software FJ con datos personales encapsulados."""

    def __init__(
        self,
        cliente_id: str,
        nombre: str,
        email: str,
        telefono: str,
        documento: str | None = None,
        activo: bool = True,
    ):
        super().__init__(cliente_id, nombre, activo=activo)
        self._email = self._validar_email(email)
        self._telefono = self._validar_telefono(telefono)
        self._documento = self._validar_documento(documento) if documento is not None else None

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, nuevo_email: str) -> None:
        self._email = self._validar_email(nuevo_email)

    @property
    def telefono(self) -> str:
        return self._telefono

    @telefono.setter
    def telefono(self, nuevo_telefono: str) -> None:
        self._telefono = self._validar_telefono(nuevo_telefono)

    @property
    def documento(self) -> str | None:
        return self._documento

    @documento.setter
    def documento(self, nuevo_documento: str | None) -> None:
        self._documento = self._validar_documento(nuevo_documento) if nuevo_documento is not None else None

    @staticmethod
    def _validar_email(email: object) -> str:
        if not isinstance(email, str) or not _EMAIL_REGEX.match(email.strip()):
            raise DatoInvalidoError(
                "El correo electrónico no tiene un formato válido.",
                campo="email",
                valor=email,
            )
        return email.strip().lower()

    @staticmethod
    def _validar_telefono(telefono: object) -> str:
        if not isinstance(telefono, str):
            raise DatoInvalidoError(
                "El teléfono debe ser una cadena de texto.",
                campo="telefono",
                valor=telefono,
            )
        limpio = "".join(ch for ch in telefono if ch.isdigit())
        if len(limpio) < 7 or len(limpio) > 15:
            raise DatoInvalidoError(
                "El teléfono debe contener entre 7 y 15 dígitos.",
                campo="telefono",
                valor=telefono,
            )
        return telefono.strip()

    @staticmethod
    def _validar_documento(documento: object) -> str:
        if not isinstance(documento, str) or len(documento.strip()) < 4:
            raise DatoInvalidoError(
                "El documento debe tener al menos 4 caracteres.",
                campo="documento",
                valor=documento,
            )
        return documento.strip()

    def validar(self) -> bool:
        self._validar_texto_no_vacio(self._id, "cliente_id")
        self._validar_texto_no_vacio(self._nombre, "nombre")
        self._validar_email(self._email)
        self._validar_telefono(self._telefono)
        if self._documento is not None:
            self._validar_documento(self._documento)
        return True

    def describir(self) -> str:
        estado = "Activo" if self._activo else "Inactivo"
        doc_txt = f" | Doc: {self._documento}" if self._documento else ""
        return f"Cliente [{self._id}] {self._nombre} ({estado}){doc_txt} | Tel: {self._telefono} | Email: {self._email}"