"""Demostración en el entorno virtual simulado y campaña simulada (sin hardware).

Reemplaza a las sondas SHT31 por las sondas simuladas: el resto del sistema (análisis,
severidad, base de datos, notificaciones y panel) es el mismo código que corre en la
Raspberry Pi. Ver docs/demo.md.
"""

from __future__ import annotations

import logging
import sys
import threading
import webbrowser
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path

from .adquisicion.simulado import (
    ESCENARIOS,
    AdquisidorCampana,
    AdquisidorDemo,
    escribir_escenario,
    leer_escenario,
    ruta_control,
)
from .config import Config, Destinatario
from .persistencia import BaseDatos
from .servicio import Monitor, Reloj

log = logging.getLogger("monitoreo.demo")


class NotificadorNulo:
    """No envía nada: la campaña simulada registra eventos pero no manda mensajes."""

    def encolar(self, *_: object) -> int:
        return 0

    def procesar(self, *_: object) -> tuple[int, int]:
        return 0, 0

    def actualizar_config(self, *_: object) -> None:
        pass


def config_demo(cfg: Config, telegram_chat: str | None = None) -> Config:
    """Fuerza las sondas simuladas y, si se pide, el canal de Telegram hacia un chat."""
    cfg = replace(cfg, sondas=replace(cfg.sondas, modo="simulado"))
    if cfg.bastidor == "Bastidor instrumentado":  # nombre de fábrica
        cfg = replace(cfg, bastidor="Bastidor simulado (demostración)")
    if telegram_chat:
        n = cfg.notificaciones
        cfg = replace(cfg, notificaciones=replace(
            n, telegram_habilitado=True,
            destinatarios=[Destinatario("Demostración", "telegram", telegram_chat)]))
    return cfg


def borrar_base(ruta: str | Path) -> None:
    for sufijo in ("", "-wal", "-shm"):
        Path(f"{ruta}{sufijo}").unlink(missing_ok=True)


def generar_campana(cfg: Config, dias: float = 7, hasta: datetime | None = None,
                    progreso=None) -> int:
    """Genera ``dias`` de lecturas simuladas, una por intervalo de muestreo, que terminan
    en ``hasta`` (ahora, por defecto). Pasa por el mismo ciclo del monitor (métricas,
    severidad y eventos), sin enviar notificaciones. Devuelve la cantidad de ciclos."""
    hasta = (hasta or datetime.now(UTC)).replace(second=0, microsecond=0)
    inicio = hasta - timedelta(days=dias)
    db = BaseDatos(cfg.base_datos)
    monitor = Monitor(cfg, db=db, adquisidor=AdquisidorCampana(inicio),
                      notificador=NotificadorNulo(), inicio=inicio)
    paso = timedelta(seconds=cfg.intervalo_muestreo_s)
    n, marca, dia_anterior = 0, inicio, -1
    registro = logging.getLogger("monitoreo")
    nivel_previo = registro.level
    registro.setLevel(logging.ERROR)  # los cambios de nivel quedan en la tabla de eventos
    try:
        while marca < hasta:
            monitor.ciclo(marca)
            n += 1
            dia = int((marca - inicio).total_seconds() // 86400)
            if progreso and dia != dia_anterior:
                progreso(dia + 1, dias)
                dia_anterior = dia
            marca += paso
    finally:
        registro.setLevel(nivel_previo)
        db.cerrar()
    return n


def _menu() -> str:
    lineas = ["", "Escenarios (escribí el número y Enter; q para salir):"]
    for i, (nombre, funcion) in enumerate(ESCENARIOS.items(), start=1):
        doc = (funcion.__doc__ or "Ambiente normal del bastidor.").strip().splitlines()[0]
        lineas.append(f"  {i}. {nombre:14} {doc}")
    return "\n".join(lineas)


def _teclado(control: Path, monitor: Monitor) -> None:
    nombres = list(ESCENARIOS)
    print(_menu(), flush=True)
    for linea in sys.stdin:
        texto = linea.strip().lower()
        if texto in ("q", "salir"):
            monitor.detener()
            print("Deteniendo la demostración…", flush=True)
            return
        elegido = None
        if texto.isdigit() and 1 <= int(texto) <= len(nombres):
            elegido = nombres[int(texto) - 1]
        elif texto in ESCENARIOS:
            elegido = texto
        if elegido:
            escribir_escenario(control, elegido)
            print(f"→ Escenario activo: {elegido}", flush=True)
        elif texto:
            print("Opción no válida." + _menu(), flush=True)


def ejecutar_demo(cfg: Config, acelerar: float = 12.0, host: str = "127.0.0.1", puerto: int = 8080,
                  escenario: str = "normal", abrir_navegador: bool = True,
                  campana_dias: float | None = None) -> None:
    from .panel import crear_app

    if campana_dias:
        borrar_base(cfg.base_datos)
        print(f"Generando {campana_dias:g} días de campaña simulada…", flush=True)
        n = generar_campana(cfg, campana_dias,
                            progreso=lambda d, total: print(f"  día {d} de {total:g}", flush=True))
        print(f"Listo: {n} ciclos registrados.", flush=True)

    control = ruta_control(cfg.base_datos)
    escribir_escenario(control, escenario)
    app = crear_app(cfg)
    hilo_panel = threading.Thread(
        target=lambda: app.run(host=host, port=puerto, threaded=True, use_reloader=False),
        name="panel", daemon=True)
    hilo_panel.start()
    url = f"http://{host}:{puerto}/"
    print(f"\nPanel: {url}   (tiempo simulado ×{acelerar:g}: un minuto cada {60 / acelerar:.0f} s)",
          flush=True)
    if abrir_navegador:
        webbrowser.open(url)

    reloj = Reloj(acelerar)
    monitor = Monitor(cfg, adquisidor=AdquisidorDemo(control, escenario), inicio=reloj.ahora())
    threading.Thread(target=_teclado, args=(control, monitor), name="teclado", daemon=True).start()
    monitor.ejecutar(reloj)
    print(f"Demostración terminada. Último escenario: {leer_escenario(control)}", flush=True)
