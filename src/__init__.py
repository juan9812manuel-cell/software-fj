"""Paquete principal del dominio de Software FJ."""

from .cliente import Cliente
from .entidad_base import EntidadBase
from .excepciones import (
    CalculoInconsistenteError,
    DatoInvalidoError,
    OperacionNoPermitidaError,
    ReservaInvalidaError,
    ServicioNoDisponibleError,
    SoftwareFJError,
)
from .gestor import GestorSoftwareFJ
from .logger import configurar_logger
from .reserva import Reserva
from .servicios import AlquilerEquipo, AsesoriaEspecializada, ReservaSala, Servicio

__all__ = [
    "AlquilerEquipo",
    "AsesoriaEspecializada",
    "CalculoInconsistenteError",
    "Cliente",
    "DatoInvalidoError",
    "EntidadBase",
    "GestorSoftwareFJ",
    "OperacionNoPermitidaError",
    "Reserva",
    "ReservaInvalidaError",
    "ReservaSala",
    "Servicio",
    "ServicioNoDisponibleError",
    "SoftwareFJError",
    "configurar_logger",
]