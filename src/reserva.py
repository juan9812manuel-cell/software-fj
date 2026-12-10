"""Modelo de Reserva que integra Cliente, Servicio, duración y transiciones de estado."""

from .cliente import Cliente
from .excepciones import (
    CalculoInconsistenteError,
    DatoInvalidoError,
    OperacionNoPermitidaError,
    ReservaInvalidaError,
    ServicioNoDisponibleError,
)
from .servicios import Servicio

ESTADOS_VALIDOS = ("PENDIENTE", "CONFIRMADA", "CANCELADA", "COMPLETADA")


class Reserva:
    """Representa una reserva de un servicio para un cliente en Software FJ."""

    def __init__(
        self,
        reserva_id: str,
        cliente: Cliente,
        servicio: Servicio,
        duracion: float,
        descuento_pct: float = 0.0,
        impuesto_pct: float = 0.0,
        parametros_extra: dict | None = None,
    ):
        if not isinstance(reserva_id, str) or not reserva_id.strip():
            raise ReservaInvalidaError(
                "El identificador de la reserva no puede estar vacío.",
                reserva_id=str(reserva_id),
                motivo="reserva_id_invalido",
            )
        if not isinstance(cliente, Cliente):
            raise ReservaInvalidaError(
                "La reserva requiere una instancia válida de Cliente.",
                reserva_id=reserva_id.strip(),
                motivo="cliente_invalido",
            )
        if not isinstance(servicio, Servicio):
            raise ReservaInvalidaError(
                "La reserva requiere una instancia válida de Servicio.",
                reserva_id=reserva_id.strip(),
                motivo="servicio_invalido",
            )
        if isinstance(duracion, bool) or not isinstance(duracion, (int, float)) or duracion <= 0:
            raise ReservaInvalidaError(
                "La duración de la reserva debe ser mayor que cero.",
                reserva_id=reserva_id.strip(),
                motivo="duracion_invalida",
            )

        self._id = reserva_id.strip()
        self._cliente = cliente
        self._servicio = servicio
        self._duracion = float(duracion)
        self._descuento_pct = float(descuento_pct)
        self._impuesto_pct = float(impuesto_pct)
        self._parametros_extra = dict(parametros_extra) if parametros_extra else {}
        self._estado = "PENDIENTE"
        self._monto_total: float | None = None

    @property
    def id(self) -> str:
        return self._id

    @property
    def cliente(self) -> Cliente:
        return self._cliente

    @property
    def servicio(self) -> Servicio:
        return self._servicio

    @property
    def duracion(self) -> float:
        return self._duracion

    @property
    def estado(self) -> str:
        return self._estado

    @property
    def monto_total(self) -> float | None:
        return self._monto_total

    def calcular_monto(self) -> float:
        """Calcula y almacena el monto total usando el servicio asociado."""
        try:
            monto = self._servicio.calcular_costo(
                cantidad=self._duracion,
                descuento_pct=self._descuento_pct,
                impuesto_pct=self._impuesto_pct,
                **self._parametros_extra,
            )
        except (DatoInvalidoError, ServicioNoDisponibleError, CalculoInconsistenteError) as exc:
            raise CalculoInconsistenteError(
                f"No fue posible calcular el monto de la reserva '{self._id}'.",
                contexto={"reserva_id": self._id, "servicio_id": self._servicio.id, "detalle": str(exc)},
            ) from exc

        if monto <= 0:
            raise CalculoInconsistenteError(
                f"El monto total calculado para la reserva '{self._id}' debe ser positivo.",
                contexto={"reserva_id": self._id, "monto": monto},
            )
        self._monto_total = monto
        return monto

    def confirmar(self) -> float:
        """Confirma la reserva si el cliente y el servicio son válidos y están disponibles."""
        if self._estado == "CANCELADA":
            raise OperacionNoPermitidaError(
                f"No se puede confirmar la reserva '{self._id}' porque está cancelada.",
                estado_actual=self._estado,
                accion="confirmar",
            )
        if self._estado == "COMPLETADA":
            raise OperacionNoPermitidaError(
                f"La reserva '{self._id}' ya fue completada.",
                estado_actual=self._estado,
                accion="confirmar",
            )
        if not self._cliente.activo:
            raise ReservaInvalidaError(
                f"El cliente '{self._cliente.nombre}' está inactivo y no puede confirmar reservas.",
                reserva_id=self._id,
                motivo="cliente_inactivo",
            )

        try:
            self._cliente.validar()
            self._servicio.verificar_disponibilidad()
            self._servicio.validar_parametros(**self._parametros_extra)
            monto = self.calcular_monto()
        except (DatoInvalidoError, ServicioNoDisponibleError, CalculoInconsistenteError) as exc:
            raise ReservaInvalidaError(
                f"Fallo al confirmar la reserva '{self._id}': {exc}",
                reserva_id=self._id,
                motivo="validacion_confirmacion",
            ) from exc

        self._estado = "CONFIRMADA"
        return monto

    def cancelar(self, motivo: str = "Cancelada por solicitud") -> None:
        """Cancela una reserva pendiente o confirmada."""
        if self._estado == "COMPLETADA":
            raise OperacionNoPermitidaError(
                f"No se puede cancelar la reserva '{self._id}' porque ya está completada.",
                estado_actual=self._estado,
                accion="cancelar",
            )
        if self._estado == "CANCELADA":
            raise OperacionNoPermitidaError(
                f"La reserva '{self._id}' ya se encuentra cancelada.",
                estado_actual=self._estado,
                accion="cancelar",
            )
        self._estado = "CANCELADA"

    def procesar(self) -> float:
        """Procesa una reserva confirmada para marcarla como completada."""
        if self._estado == "PENDIENTE":
            self.confirmar()
        if self._estado != "CONFIRMADA":
            raise OperacionNoPermitidaError(
                f"Solo se pueden procesar reservas confirmadas; estado actual de '{self._id}': {self._estado}.",
                estado_actual=self._estado,
                accion="procesar",
            )
        monto = self._monto_total if self._monto_total is not None else self.calcular_monto()
        self._estado = "COMPLETADA"
        return monto

    def describir(self) -> str:
        monto_txt = f"${self._monto_total:.2f}" if self._monto_total is not None else "Pendiente de cálculo"
        return (
            f"Reserva [{self._id}] | Estado: {self._estado} | "
            f"Cliente: {self._cliente.nombre} | Servicio: {self._servicio.nombre} | "
            f"Duración: {self._duracion} | Total: {monto_txt}"
        )

    def __repr__(self) -> str:
        return f"<Reserva id={self._id!r} estado={self._estado!r} cliente={self._cliente.id!r} servicio={self._servicio.id!r}>"