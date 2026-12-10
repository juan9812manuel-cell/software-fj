"""Clase abstracta base para entidades del sistema Software FJ."""

from abc import ABC, abstractmethod
from datetime import datetime, timezone

from .excepciones import DatoInvalidoError


class EntidadBase(ABC):
    """Representa una entidad general con identidad y validación base."""

    def __init__(self, entidad_id: str, nombre: str, activo: bool = True):
        self._id = self._validar_texto_no_vacio(entidad_id, "entidad_id")
        self._nombre = self._validar_texto_no_vacio(nombre, "nombre")
        if not isinstance(activo, bool):
            raise DatoInvalidoError("El campo 'activo' debe ser booleano.", campo="activo", valor=activo)
        self._activo = activo
        self._creado_en = datetime.now(timezone.utc)

    @property
    def id(self) -> str:
        return self._id

    @property
    def nombre(self) -> str:
        return self._nombre

    @nombre.setter
    def nombre(self, nuevo_nombre: str) -> None:
        self._nombre = self._validar_texto_no_vacio(nuevo_nombre, "nombre")

    @property
    def activo(self) -> bool:
        return self._activo

    def activar(self) -> None:
        self._activo = True

    def desactivar(self) -> None:
        self._activo = False

    @property
    def creado_en(self) -> datetime:
        return self._creado_en

    @staticmethod
    def _validar_texto_no_vacio(valor: object, campo: str) -> str:
        if not isinstance(valor, str) or not valor.strip():
            raise DatoInvalidoError(
                f"El campo '{campo}' debe ser un texto no vacío.",
                campo=campo,
                valor=valor,
            )
        return valor.strip()

    @abstractmethod
    def describir(self) -> str:
        """Devuelve una descripción legible de la entidad."""

    @abstractmethod
    def validar(self) -> bool:
        """Valida la consistencia interna de la entidad."""

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} id={self._id!r} nombre={self._nombre!r} activo={self._activo}>"