"""Excepciones personalizadas para el sistema de gestión de Software FJ."""


class SoftwareFJError(Exception):
    """Excepción base para todos los errores de dominio de Software FJ."""

    def __init__(self, mensaje: str, codigo: str = "ERR_GENERAL", detalles: dict | None = None):
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.codigo = codigo
        self.detalles = detalles or {}

    def __str__(self) -> str:
        if self.detalles:
            return f"[{self.codigo}] {self.mensaje} | Detalles: {self.detalles}"
        return f"[{self.codigo}] {self.mensaje}"


class DatoInvalidoError(SoftwareFJError):
    """Error lanzado cuando un campo, parámetro o formato no cumple las reglas."""

    def __init__(self, mensaje: str, campo: str | None = None, valor: object = None):
        detalles = {}
        if campo is not None:
            detalles["campo"] = campo
        if valor is not None:
            detalles["valor"] = repr(valor)
        super().__init__(mensaje, codigo="ERR_DATO_INVALIDO", detalles=detalles)


class OperacionNoPermitidaError(SoftwareFJError):
    """Error lanzado ante transiciones de estado o acciones no autorizadas."""

    def __init__(self, mensaje: str, estado_actual: str | None = None, accion: str | None = None):
        detalles = {}
        if estado_actual is not None:
            detalles["estado_actual"] = estado_actual
        if accion is not None:
            detalles["accion"] = accion
        super().__init__(mensaje, codigo="ERR_OPERACION_NO_PERMITIDA", detalles=detalles)


class ServicioNoDisponibleError(SoftwareFJError):
    """Error lanzado cuando un servicio está inactivo, sin cupo o fuera de disponibilidad."""

    def __init__(self, mensaje: str, servicio_id: str | None = None, nombre_servicio: str | None = None):
        detalles = {}
        if servicio_id is not None:
            detalles["servicio_id"] = servicio_id
        if nombre_servicio is not None:
            detalles["nombre_servicio"] = nombre_servicio
        super().__init__(mensaje, codigo="ERR_SERVICIO_NO_DISPONIBLE", detalles=detalles)


class ReservaInvalidaError(SoftwareFJError):
    """Error lanzado cuando una reserva tiene datos, duración o flujo inconsistentes."""

    def __init__(self, mensaje: str, reserva_id: str | None = None, motivo: str | None = None):
        detalles = {}
        if reserva_id is not None:
            detalles["reserva_id"] = reserva_id
        if motivo is not None:
            detalles["motivo"] = motivo
        super().__init__(mensaje, codigo="ERR_RESERVA_INVALIDA", detalles=detalles)


class CalculoInconsistenteError(SoftwareFJError):
    """Error lanzado cuando un cálculo financiero o de duración resulta inválido."""

    def __init__(self, mensaje: str, contexto: dict | None = None):
        super().__init__(mensaje, codigo="ERR_CALCULO_INCONSISTENTE", detalles=contexto or {})