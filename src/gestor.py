"""Gestor central en memoria (listas y objetos) con registro de eventos y errores."""

from __future__ import annotations

import logging
from typing import Any

from .cliente import Cliente
from .excepciones import (
    CalculoInconsistenteError,
    DatoInvalidoError,
    OperacionNoPermitidaError,
    ReservaInvalidaError,
    ServicioNoDisponibleError,
    SoftwareFJError,
)
from .reserva import Reserva
from .servicios import Servicio


class GestorSoftwareFJ:
    """Coordina clientes, servicios y reservas de Software FJ sin bases de datos."""

    def __init__(self, logger: logging.Logger):
        self._logger = logger
        self._clientes: list[Cliente] = []
        self._servicios: list[Servicio] = []
        self._reservas: list[Reserva] = []
        self._historial_eventos: list[str] = []

    @property
    def clientes(self) -> list[Cliente]:
        return list(self._clientes)

    @property
    def servicios(self) -> list[Servicio]:
        return list(self._servicios)

    @property
    def reservas(self) -> list[Reserva]:
        return list(self._reservas)

    def _registrar_evento(self, mensaje: str) -> None:
        self._historial_eventos.append(mensaje)
        self._logger.info(mensaje)

    def _registrar_error(self, contexto: str, exc: Exception) -> None:
        mensaje = f"{contexto} | {type(exc).__name__}: {exc}"
        self._historial_eventos.append(f"ERROR -> {mensaje}")
        self._logger.error(mensaje)

    def buscar_cliente(self, cliente_id: str) -> Cliente:
        for cliente in self._clientes:
            if cliente.id == cliente_id:
                return cliente
        raise DatoInvalidoError(
            f"No existe un cliente registrado con el ID '{cliente_id}'.",
            campo="cliente_id",
            valor=cliente_id,
        )

    def buscar_servicio(self, servicio_id: str) -> Servicio:
        for servicio in self._servicios:
            if servicio.id == servicio_id:
                return servicio
        raise ServicioNoDisponibleError(
            f"No existe un servicio registrado con el ID '{servicio_id}'.",
            servicio_id=servicio_id,
        )

    def buscar_reserva(self, reserva_id: str) -> Reserva:
        for reserva in self._reservas:
            if reserva.id == reserva_id:
                return reserva
        raise ReservaInvalidaError(
            f"No existe una reserva registrada con el ID '{reserva_id}'.",
            reserva_id=reserva_id,
            motivo="no_encontrada",
        )

    def registrar_cliente(
        self,
        cliente_id: str,
        nombre: str,
        email: str,
        telefono: str,
        documento: str | None = None,
        activo: bool = True,
    ) -> Cliente | None:
        """Registra un cliente usando try/except/else/finally y registra en el log."""
        cliente_creado: Cliente | None = None
        try:
            if any(c.id == cliente_id for c in self._clientes):
                raise DatoInvalidoError(
                    f"Ya existe un cliente con el ID '{cliente_id}'.",
                    campo="cliente_id",
                    valor=cliente_id,
                )
            cliente_creado = Cliente(
                cliente_id=cliente_id,
                nombre=nombre,
                email=email,
                telefono=telefono,
                documento=documento,
                activo=activo,
            )
            cliente_creado.validar()
        except SoftwareFJError as exc:
            self._registrar_error(f"Registro de cliente '{cliente_id}' rechazado", exc)
            return None
        except Exception as exc:
            envuelto = DatoInvalidoError(
                f"Error inesperado al registrar el cliente '{cliente_id}'.",
                campo="cliente",
                valor=cliente_id,
            )
            self._registrar_error(f"Fallo inesperado en cliente '{cliente_id}'", envuelto)
            return None
        else:
            self._clientes.append(cliente_creado)
            self._registrar_evento(f"Cliente registrado: {cliente_creado.describir()}")
            return cliente_creado
        finally:
            self._logger.debug("Finalizada operación registrar_cliente para ID=%s", cliente_id)

    def registrar_servicio(self, servicio: Servicio) -> Servicio | None:
        """Agrega una instancia de Servicio a la lista interna tras validarla."""
        try:
            if not isinstance(servicio, Servicio):
                raise DatoInvalidoError(
                    "Solo se pueden registrar objetos que hereden de Servicio.",
                    campo="servicio",
                    valor=type(servicio).__name__,
                )
            if any(s.id == servicio.id for s in self._servicios):
                raise DatoInvalidoError(
                    f"Ya existe un servicio con el ID '{servicio.id}'.",
                    campo="servicio_id",
                    valor=servicio.id,
                )
            servicio.validar()
        except SoftwareFJError as exc:
            id_ref = getattr(servicio, "id", "desconocido")
            self._registrar_error(f"Registro de servicio '{id_ref}' rechazado", exc)
            return None
        else:
            self._servicios.append(servicio)
            self._registrar_evento(f"Servicio registrado: {servicio.describir()}")
            return servicio
        finally:
            self._logger.debug("Finalizada operación registrar_servicio")

    def crear_reserva(
        self,
        reserva_id: str,
        cliente_id: str,
        servicio_id: str,
        duracion: float,
        descuento_pct: float = 0.0,
        impuesto_pct: float = 0.0,
        parametros_extra: dict[str, Any] | None = None,
        confirmar_inmediatamente: bool = False,
    ) -> Reserva | None:
        """Crea una reserva vinculando cliente y servicio, encadenando errores si fallan."""
        try:
            if any(r.id == reserva_id for r in self._reservas):
                raise ReservaInvalidaError(
                    f"Ya existe una reserva con el ID '{reserva_id}'.",
                    reserva_id=reserva_id,
                    motivo="id_duplicado",
                )
            try:
                cliente = self.buscar_cliente(cliente_id)
                servicio = self.buscar_servicio(servicio_id)
            except SoftwareFJError as exc:
                raise ReservaInvalidaError(
                    f"No se pudo crear la reserva '{reserva_id}' por referencias inválidas.",
                    reserva_id=reserva_id,
                    motivo="referencia_invalida",
                ) from exc

            reserva = Reserva(
                reserva_id=reserva_id,
                cliente=cliente,
                servicio=servicio,
                duracion=duracion,
                descuento_pct=descuento_pct,
                impuesto_pct=impuesto_pct,
                parametros_extra=parametros_extra,
            )
            reserva.calcular_monto()
            if confirmar_inmediatamente:
                reserva.confirmar()
        except SoftwareFJError as exc:
            self._registrar_error(f"Creación de reserva '{reserva_id}' fallida", exc)
            return None
        else:
            self._reservas.append(reserva)
            self._registrar_evento(f"Reserva creada: {reserva.describir()}")
            return reserva
        finally:
            self._logger.debug("Finalizada operación crear_reserva para ID=%s", reserva_id)

    def confirmar_reserva(self, reserva_id: str) -> float | None:
        """Confirma una reserva existente."""
        try:
            reserva = self.buscar_reserva(reserva_id)
            monto = reserva.confirmar()
        except SoftwareFJError as exc:
            self._registrar_error(f"Confirmación de reserva '{reserva_id}' fallida", exc)
            return None
        else:
            self._registrar_evento(f"Reserva confirmada [{reserva_id}] por ${monto:.2f}")
            return monto

    def cancelar_reserva(self, reserva_id: str, motivo: str = "Cancelada") -> bool:
        """Cancela una reserva existente."""
        try:
            reserva = self.buscar_reserva(reserva_id)
            reserva.cancelar(motivo=motivo)
        except SoftwareFJError as exc:
            self._registrar_error(f"Cancelación de reserva '{reserva_id}' fallida", exc)
            return False
        else:
            self._registrar_evento(f"Reserva cancelada [{reserva_id}] | Motivo: {motivo}")
            return True

    def procesar_reserva(self, reserva_id: str) -> float | None:
        """Procesa una reserva y registra su cierre."""
        try:
            reserva = self.buscar_reserva(reserva_id)
            monto = reserva.procesar()
        except SoftwareFJError as exc:
            self._registrar_error(f"Procesamiento de reserva '{reserva_id}' fallido", exc)
            return None
        else:
            self._registrar_evento(f"Reserva completada [{reserva_id}] | Total: ${monto:.2f}")
            return monto

    def calcular_cotizacion_servicio(
        self,
        servicio_id: str,
        cantidad: float = 1.0,
        descuento_pct: float = 0.0,
        impuesto_pct: float = 0.0,
        **kwargs: Any,
    ) -> float | None:
        """Demuestra polimorfismo y sobrecarga de parámetros en cálculo de costos."""
        try:
            servicio = self.buscar_servicio(servicio_id)
            total = servicio.calcular_costo(
                cantidad=cantidad,
                descuento_pct=descuento_pct,
                impuesto_pct=impuesto_pct,
                **kwargs,
            )
        except SoftwareFJError as exc:
            self._registrar_error(f"Cotización de servicio '{servicio_id}' fallida", exc)
            return None
        else:
            self._registrar_evento(
                f"Cotización [{servicio_id}] cant={cantidad}, desc={descuento_pct}%, imp={impuesto_pct}% -> ${total:.2f}"
            )
            return total