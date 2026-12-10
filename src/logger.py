"""Configuración y utilidades de logging para Software FJ."""

import logging
from pathlib import Path


def configurar_logger(
    nombre: str = "SoftwareFJ",
    archivo_log: str | Path = "software_fj.log",
    nivel: int = logging.INFO,
) -> logging.Logger:
    """Crea o recupera un logger configurado para consola y archivo."""
    logger = logging.getLogger(nombre)
    logger.setLevel(nivel)
    logger.propagate = False

    ruta_log = Path(archivo_log)
    ruta_log.parent.mkdir(parents=True, exist_ok=True)

    formato = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    tiene_file_handler = any(
        isinstance(h, logging.FileHandler) and Path(h.baseFilename) == ruta_log.resolve()
        for h in logger.handlers
    )
    if not tiene_file_handler:
        file_handler = logging.FileHandler(ruta_log, mode="a", encoding="utf-8")
        file_handler.setLevel(nivel)
        file_handler.setFormatter(formato)
        logger.addHandler(file_handler)

    tiene_stream_handler = any(
        isinstance(h, logging.StreamHandler) and not isinstance(h, logging.FileHandler)
        for h in logger.handlers
    )
    if not tiene_stream_handler:
        stream_handler = logging.StreamHandler()
        stream_handler.setLevel(nivel)
        stream_handler.setFormatter(formato)
        logger.addHandler(stream_handler)

    return logger