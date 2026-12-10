"""Punto de entrada y simulación integral del sistema Software FJ (sin base de datos)."""

from pathlib import Path

from src.excepciones import DatoInvalidoError, ServicioNoDisponibleError
from src.gestor import GestorSoftwareFJ
from src.logger import configurar_logger
from src.servicios import AlquilerEquipo, AsesoriaEspecializada, ReservaSala


def ejecutar_simulacion() -> None:
    ruta_log = Path(__file__).resolve().parent / "software_fj.log"
    logger = configurar_logger(nombre="SoftwareFJ", archivo_log=ruta_log)
    gestor = GestorSoftwareFJ(logger=logger)

    print("=" * 72)
    print("SIMULACIÓN INTEGRAL - SISTEMA DE GESTIÓN SOFTWARE FJ")
    print("=" * 72)

    # 1. Registro válido de clientes
    print("\n--- 1. Registro de clientes (válidos e inválidos) ---")
    c1 = gestor.registrar_cliente("CLI-01", "Laura Gómez", "laura.gomez@empresa.co", "3104567890", "10203040")
    c2 = gestor.registrar_cliente("CLI-02", "Carlos Ruiz", "cruiz@techstudio.com", "3209876543", "90807060")
    c3 = gestor.registrar_cliente("CLI-03", "Ana Torres", "ana.torres@cliente.org", "3001122334", activo=False)

    # 2. Registro inválido de cliente (correo mal formado)
    gestor.registrar_cliente("CLI-04", "Pedro Inválido", "correo-sin-arroba", "3112223344", "11122233")

    # 3. Creación de servicios especializados (polimorfismo: Sala, Equipo, Asesoría)
    print("\n--- 2. Creación de servicios (válidos e inválidos) ---")
    try:
        sala_a = ReservaSala("SRV-SALA-1", "Sala Ejecutiva Norte", tarifa_base=80.0, capacidad_maxima=12, recargo_persona_extra=5.0)
        equipo_nb = AlquilerEquipo("SRV-EQ-1", "Workstation Workstation-X", tarifa_base=35.0, unidades_disponibles=6, tarifa_seguro_diario=6.0)
        asesoria_ar = AsesoriaEspecializada("SRV-ASE-1", "Consultoría Cloud & Microservicios", tarifa_base=120.0, especialidad="Arquitectura de Software", nivel="avanzada")
        sala_inactiva = ReservaSala("SRV-SALA-2", "Auditorio Mantenimiento", tarifa_base=150.0, capacidad_maxima=40, disponible=False)
    except DatoInvalidoError as exc:
        logger.error("Error al instanciar servicios base: %s", exc)
        return

    gestor.registrar_servicio(sala_a)
    gestor.registrar_servicio(equipo_nb)
    gestor.registrar_servicio(asesoria_ar)
    gestor.registrar_servicio(sala_inactiva)

    # 4. Intento inválido de crear servicio (tarifa negativa)
    try:
        servicio_malo = AlquilerEquipo("SRV-EQ-ERR", "Servidor Inválido", tarifa_base=-20.0, unidades_disponibles=2)
        gestor.registrar_servicio(servicio_malo)
    except DatoInvalidoError as exc:
        logger.error("Creación de servicio inválida detectada: %s", exc)

    # 5. Cotizaciones con variantes de parámetros (sobrecarga / argumentos opcionales)
    print("\n--- 3. Cálculo polimórfico de costos ---")
    gestor.calcular_cotizacion_servicio("SRV-SALA-1", cantidad=3, asistentes=10, descuento_pct=10, impuesto_pct=19)
    gestor.calcular_cotizacion_servicio("SRV-EQ-1", cantidad=4, unidades=2, incluir_seguro=True, impuesto_pct=19)
    gestor.calcular_cotizacion_servicio("SRV-ASE-1", cantidad=5, nivel="arquitectura", descuento_pct=5)

    # 6. Reservas exitosas
    print("\n--- 4. Reservas exitosas, cancelación y casos fallidos ---")
    r1 = gestor.crear_reserva(
        reserva_id="RES-001",
        cliente_id="CLI-01",
        servicio_id="SRV-SALA-1",
        duracion=2.0,
        descuento_pct=5.0,
        impuesto_pct=19.0,
        parametros_extra={"asistentes": 6},
        confirmar_inmediatamente=True,
    )
    if r1:
        gestor.procesar_reserva("RES-001")

    r2 = gestor.crear_reserva(
        reserva_id="RES-002",
        cliente_id="CLI-02",
        servicio_id="SRV-EQ-1",
        duracion=3.0,
        impuesto_pct=19.0,
        parametros_extra={"unidades": 2, "incluir_seguro": True},
        confirmar_inmediatamente=True,
    )

    # 7. Cancelación válida y operación no permitida tras cancelar
    if r2:
        gestor.cancelar_reserva("RES-002", motivo="Cambio de agenda del cliente")
        gestor.confirmar_reserva("RES-002")  # Debe fallar por estar cancelada

    # 8. Reservas fallidas controladas (servicio no disponible, cupo excedido, cliente inactivo, cliente inexistente)
    gestor.crear_reserva("RES-003", "CLI-01", "SRV-SALA-2", duracion=2.0, confirmar_inmediatamente=True)
    gestor.crear_reserva("RES-004", "CLI-02", "SRV-EQ-1", duracion=2.0, parametros_extra={"unidades": 50}, confirmar_inmediatamente=True)
    gestor.crear_reserva("RES-005", "CLI-03", "SRV-ASE-1", duracion=1.5, confirmar_inmediatamente=True)
    gestor.crear_reserva("RES-006", "CLI-INEXISTENTE", "SRV-SALA-1", duracion=1.0)

    # 9. Resumen final en consola
    print("\n" + "=" * 72)
    print("RESUMEN FINAL EN MEMORIA")
    print("=" * 72)
    print(f"Clientes registrados: {len(gestor.clientes)}")
    for c in gestor.clientes:
        print("  -", c.describir())

    print(f"\nServicios registrados: {len(gestor.servicios)}")
    for s in gestor.servicios:
        print("  -", s.describir())

    print(f"\nReservas registradas: {len(gestor.reservas)}")
    for r in gestor.reservas:
        print("  -", r.describir())

    print(f"\nArchivo de logs generado en: {ruta_log}")


if __name__ == "__main__":
    try:
        ejecutar_simulacion()
    except ServicioNoDisponibleError as exc:
        print(f"Error de disponibilidad no controlado: {exc}")