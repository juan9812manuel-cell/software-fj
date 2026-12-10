"""Clases abstracta y especializadas para los servicios de Software FJ."""

from abc import abstractmethod

from .entidad_base import EntidadBase
from .excepciones import CalculoInconsistenteError, DatoInvalidoError, ServicioNoDisponibleError


class Servicio(EntidadBase):
    """Clase abstracta base para los servicios ofrecidos por Software FJ."""

    def __init__(
        self,
        servicio_id: str,
        nombre: str,
        tarifa_base: float,
        disponible: bool = True,
        activo: bool = True,
    ):
        super().__init__(servicio_id, nombre, activo=activo)
        self._tarifa_base = self._validar_monto_positivo(tarifa_base, "tarifa_base")
        if not isinstance(disponible, bool):
            raise DatoInvalidoError(
                "El campo 'disponible' debe ser booleano.",
                campo="disponible",
                valor=disponible,
            )
        self._disponible = disponible

    @property
    def tarifa_base(self) -> float:
        return self._tarifa_base

    @tarifa_base.setter
    def tarifa_base(self, valor: float) -> None:
        self._tarifa_base = self._validar_monto_positivo(valor, "tarifa_base")

    @property
    def disponible(self) -> bool:
        return self._disponible

    def marcar_disponible(self) -> None:
        if not self._activo:
            raise ServicioNoDisponibleError(
                "No se puede marcar como disponible un servicio inactivo.",
                servicio_id=self._id,
                nombre_servicio=self._nombre,
            )
        self._disponible = True

    def marcar_no_disponible(self) -> None:
        self._disponible = False

    @staticmethod
    def _validar_monto_positivo(valor: object, campo: str) -> float:
        if isinstance(valor, bool) or not isinstance(valor, (int, float)) or valor <= 0:
            raise DatoInvalidoError(
                f"El campo '{campo}' debe ser un número mayor que cero.",
                campo=campo,
                valor=valor,
            )
        return float(valor)

    @staticmethod
    def _validar_cantidad_positiva(cantidad: object, campo: str = "duracion") -> float:
        if isinstance(cantidad, bool) or not isinstance(cantidad, (int, float)) or cantidad <= 0:
            raise DatoInvalidoError(
                f"El campo '{campo}' debe ser un número positivo.",
                campo=campo,
                valor=cantidad,
            )
        return float(cantidad)

    def _calcular_total_con_ajustes(
        self,
        subtotal: float,
        descuento_pct: float = 0.0,
        impuesto_pct: float = 0.0,
    ) -> float:
        if isinstance(subtotal, bool) or not isinstance(subtotal, (int, float)) or subtotal < 0:
            raise CalculoInconsistenteError(
                "El subtotal calculado no puede ser negativo.",
                contexto={"subtotal": subtotal, "servicio_id": self._id},
            )
        if (
            isinstance(descuento_pct, bool)
            or not isinstance(descuento_pct, (int, float))
            or not (0.0 <= descuento_pct < 100.0)
        ):
            raise DatoInvalidoError(
                "El porcentaje de descuento debe estar entre 0 y 99.99.",
                campo="descuento_pct",
                valor=descuento_pct,
            )
        if (
            isinstance(impuesto_pct, bool)
            or not isinstance(impuesto_pct, (int, float))
            or not (0.0 <= impuesto_pct <= 100.0)
        ):
            raise DatoInvalidoError(
                "El porcentaje de impuesto debe estar entre 0 y 100.",
                campo="impuesto_pct",
                valor=impuesto_pct,
            )

        con_descuento = float(subtotal) * (1.0 - float(descuento_pct) / 100.0)
        if con_descuento < 0:
            raise CalculoInconsistenteError(
                "El monto tras aplicar descuento resultó negativo.",
                contexto={"subtotal": subtotal, "descuento_pct": descuento_pct},
            )
        total = con_descuento * (1.0 + float(impuesto_pct) / 100.0)
        return round(total, 2)

    def verificar_disponibilidad(self) -> None:
        if not self._activo or not self._disponible:
            raise ServicioNoDisponibleError(
                f"El servicio '{self._nombre}' no está disponible actualmente.",
                servicio_id=self._id,
                nombre_servicio=self._nombre,
            )

    @abstractmethod
    def calcular_costo(
        self,
        cantidad: float = 1.0,
        descuento_pct: float = 0.0,
        impuesto_pct: float = 0.0,
        **kwargs: object,
    ) -> float:
        """Calcula el costo del servicio según sus reglas y parámetros opcionales."""

    @abstractmethod
    def validar_parametros(self, **kwargs: object) -> bool:
        """Valida parámetros específicos del servicio."""


class ReservaSala(Servicio):
    """Servicio de reserva de salas por horas con capacidad y recargo por asistentes extra."""

    def __init__(
        self,
        servicio_id: str,
        nombre: str,
        tarifa_base: float,
        capacidad_maxima: int,
        recargo_persona_extra: float = 0.0,
        disponible: bool = True,
        activo: bool = True,
    ):
        super().__init__(servicio_id, nombre, tarifa_base, disponible=disponible, activo=activo)
        if isinstance(capacidad_maxima, bool) or not isinstance(capacidad_maxima, int) or capacidad_maxima <= 0:
            raise DatoInvalidoError(
                "La capacidad máxima de la sala debe ser un entero positivo.",
                campo="capacidad_maxima",
                valor=capacidad_maxima,
            )
        if (
            isinstance(recargo_persona_extra, bool)
            or not isinstance(recargo_persona_extra, (int, float))
            or recargo_persona_extra < 0
        ):
            raise DatoInvalidoError(
                "El recargo por persona extra no puede ser negativo.",
                campo="recargo_persona_extra",
                valor=recargo_persona_extra,
            )
        self._capacidad_maxima = capacidad_maxima
        self._recargo_persona_extra = float(recargo_persona_extra)

    @property
    def capacidad_maxima(self) -> int:
        return self._capacidad_maxima

    @property
    def recargo_persona_extra(self) -> float:
        return self._recargo_persona_extra

    def validar_parametros(self, **kwargs: object) -> bool:
        if "asistentes" in kwargs and kwargs["asistentes"] is not None:
            asistentes = kwargs["asistentes"]
            if isinstance(asistentes, bool) or not isinstance(asistentes, int) or asistentes <= 0:
                raise DatoInvalidoError(
                    "El número de asistentes debe ser un entero positivo.",
                    campo="asistentes",
                    valor=asistentes,
                )
            if asistentes > self._capacidad_maxima:
                raise DatoInvalidoError(
                    f"El número de asistentes ({asistentes}) supera la capacidad máxima ({self._capacidad_maxima}).",
                    campo="asistentes",
                    valor=asistentes,
                )
        return True

    def validar(self) -> bool:
        self._validar_monto_positivo(self._tarifa_base, "tarifa_base")
        return self.validar_parametros(asistentes=self._capacidad_maxima)

    def calcular_costo(
        self,
        cantidad: float = 1.0,
        descuento_pct: float = 0.0,
        impuesto_pct: float = 0.0,
        asistentes: int | None = None,
        **kwargs: object,
    ) -> float:
        horas = self._validar_cantidad_positiva(cantidad, "horas")
        self.validar_parametros(asistentes=asistentes)
        subtotal = horas * self._tarifa_base
        if asistentes is not None and asistentes > self._capacidad_maxima // 2:
            extras = max(0, asistentes - (self._capacidad_maxima // 2))
            subtotal += extras * self._recargo_persona_extra * horas
        return self._calcular_total_con_ajustes(
            subtotal,
            descuento_pct=descuento_pct,
            impuesto_pct=impuesto_pct,
        )

    def describir(self) -> str:
        estado = "Disponible" if (self._activo and self._disponible) else "No disponible"
        return (
            f"Reserva de Sala [{self._id}] {self._nombre} ({estado}) | "
            f"Tarifa/h: ${self._tarifa_base:.2f} | Capacidad máx.: {self._capacidad_maxima}"
        )


class AlquilerEquipo(Servicio):
    """Servicio de alquiler de equipos tecnológicos con seguro opcional y unidades."""

    def __init__(
        self,
        servicio_id: str,
        nombre: str,
        tarifa_base: float,
        unidades_disponibles: int,
        tarifa_seguro_diario: float = 0.0,
        disponible: bool = True,
        activo: bool = True,
    ):
        super().__init__(servicio_id, nombre, tarifa_base, disponible=disponible, activo=activo)
        if (
            isinstance(unidades_disponibles, bool)
            or not isinstance(unidades_disponibles, int)
            or unidades_disponibles < 0
        ):
            raise DatoInvalidoError(
                "Las unidades disponibles deben ser un entero mayor o igual a cero.",
                campo="unidades_disponibles",
                valor=unidades_disponibles,
            )
        if (
            isinstance(tarifa_seguro_diario, bool)
            or not isinstance(tarifa_seguro_diario, (int, float))
            or tarifa_seguro_diario < 0
        ):
            raise DatoInvalidoError(
                "La tarifa de seguro diario no puede ser negativa.",
                campo="tarifa_seguro_diario",
                valor=tarifa_seguro_diario,
            )
        self._unidades_disponibles = unidades_disponibles
        self._tarifa_seguro_diario = float(tarifa_seguro_diario)

    @property
    def unidades_disponibles(self) -> int:
        return self._unidades_disponibles

    def validar_parametros(self, **kwargs: object) -> bool:
        if "unidades" in kwargs and kwargs["unidades"] is not None:
            unidades = kwargs["unidades"]
            if isinstance(unidades, bool) or not isinstance(unidades, int) or unidades <= 0:
                raise DatoInvalidoError(
                    "La cantidad de unidades a alquilar debe ser un entero positivo.",
                    campo="unidades",
                    valor=unidades,
                )
            if unidades > self._unidades_disponibles:
                raise ServicioNoDisponibleError(
                    f"Solo hay {self._unidades_disponibles} unidades disponibles de '{self._nombre}'.",
                    servicio_id=self._id,
                    nombre_servicio=self._nombre,
                )
        if "incluir_seguro" in kwargs and not isinstance(kwargs["incluir_seguro"], bool):
            raise DatoInvalidoError(
                "El parámetro 'incluir_seguro' debe ser booleano.",
                campo="incluir_seguro",
                valor=kwargs["incluir_seguro"],
            )
        return True

    def validar(self) -> bool:
        self._validar_monto_positivo(self._tarifa_base, "tarifa_base")
        if self._unidades_disponibles < 0:
            raise DatoInvalidoError(
                "Unidades disponibles negativas.",
                campo="unidades_disponibles",
                valor=self._unidades_disponibles,
            )
        return True

    def calcular_costo(
        self,
        cantidad: float = 1.0,
        descuento_pct: float = 0.0,
        impuesto_pct: float = 0.0,
        unidades: int = 1,
        incluir_seguro: bool = False,
        **kwargs: object,
    ) -> float:
        dias = self._validar_cantidad_positiva(cantidad, "dias")
        self.validar_parametros(unidades=unidades, incluir_seguro=incluir_seguro)
        costo_equipo = dias * unidades * self._tarifa_base
        costo_seguro = (dias * unidades * self._tarifa_seguro_diario) if incluir_seguro else 0.0
        subtotal = costo_equipo + costo_seguro
        return self._calcular_total_con_ajustes(
            subtotal,
            descuento_pct=descuento_pct,
            impuesto_pct=impuesto_pct,
        )

    def describir(self) -> str:
        estado = "Disponible" if (self._activo and self._disponible and self._unidades_disponibles > 0) else "No disponible"
        return (
            f"Alquiler de Equipo [{self._id}] {self._nombre} ({estado}) | "
            f"Tarifa/día: ${self._tarifa_base:.2f} | Stock: {self._unidades_disponibles}"
        )


class AsesoriaEspecializada(Servicio):
    """Servicio de asesoría técnica o estratégica con nivel de complejidad."""

    MULTIPLICADORES_NIVEL = {
        "basica": 1.0,
        "avanzada": 1.35,
        "arquitectura": 1.75,
    }

    def __init__(
        self,
        servicio_id: str,
        nombre: str,
        tarifa_base: float,
        especialidad: str,
        nivel: str = "basica",
        disponible: bool = True,
        activo: bool = True,
    ):
        super().__init__(servicio_id, nombre, tarifa_base, disponible=disponible, activo=activo)
        self._especialidad = self._validar_texto_no_vacio(especialidad, "especialidad")
        self._nivel = self._validar_nivel(nivel)

    @property
    def especialidad(self) -> str:
        return self._especialidad

    @property
    def nivel(self) -> str:
        return self._nivel

    @staticmethod
    def _validar_nivel(nivel: object) -> str:
        if not isinstance(nivel, str) or nivel.strip().lower() not in AsesoriaEspecializada.MULTIPLICADORES_NIVEL:
            raise DatoInvalidoError(
                f"Nivel de asesoría no válido. Opciones: {list(AsesoriaEspecializada.MULTIPLICADORES_NIVEL.keys())}",
                campo="nivel",
                valor=nivel,
            )
        return nivel.strip().lower()

    def validar_parametros(self, **kwargs: object) -> bool:
        if "nivel" in kwargs and kwargs["nivel"] is not None:
            self._validar_nivel(kwargs["nivel"])
        return True

    def validar(self) -> bool:
        self._validar_texto_no_vacio(self._especialidad, "especialidad")
        self._validar_nivel(self._nivel)
        return True

    def calcular_costo(
        self,
        cantidad: float = 1.0,
        descuento_pct: float = 0.0,
        impuesto_pct: float = 0.0,
        nivel: str | None = None,
        **kwargs: object,
    ) -> float:
        horas = self._validar_cantidad_positiva(cantidad, "horas")
        nivel_efectivo = self._validar_nivel(nivel) if nivel is not None else self._nivel
        factor = self.MULTIPLICADORES_NIVEL[nivel_efectivo]
        subtotal = horas * self._tarifa_base * factor
        return self._calcular_total_con_ajustes(
            subtotal,
            descuento_pct=descuento_pct,
            impuesto_pct=impuesto_pct,
        )

    def describir(self) -> str:
        estado = "Disponible" if (self._activo and self._disponible) else "No disponible"
        return (
            f"Asesoría Especializada [{self._id}] {self._nombre} ({estado}) | "
            f"Área: {self._especialidad} | Nivel: {self._nivel} | Tarifa base/h: ${self._tarifa_base:.2f}"
        )