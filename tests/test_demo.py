"""Demostración en vivo y campaña simulada (entorno virtual simulado, sin hardware)."""

from datetime import UTC, datetime, timedelta

from monitoreo.__main__ import _por_defecto
from monitoreo.adquisicion.simulado import (
    AdquisidorCampana,
    AdquisidorDemo,
    escribir_escenario,
    leer_escenario,
    ruta_control,
)
from monitoreo.demo import config_demo, generar_campana
from monitoreo.modelos import Nivel
from monitoreo.panel import crear_app
from monitoreo.persistencia import BaseDatos


def test_configuracion_por_defecto_trae_umbrales():
    cfg = _por_defecto("x.db")
    assert "temperatura_entrada" in cfg.umbrales


def test_archivo_de_control(tmp_path):
    ruta = ruta_control(tmp_path / "datos" / "demo.db")
    assert leer_escenario(ruta) is None
    escribir_escenario(ruta, "agua")
    assert leer_escenario(ruta) == "agua"
    ruta.write_text("inexistente", encoding="utf-8")
    assert leer_escenario(ruta) is None


def test_cambio_de_escenario_en_vivo_reinicia_el_evento(tmp_path):
    ruta = tmp_path / "escenario_demo.txt"
    escribir_escenario(ruta, "normal")
    sondas = AdquisidorDemo(ruta)
    t0 = datetime(2026, 12, 11, 12, 0, tzinfo=UTC)
    assert not sondas.leer_ciclo(t0).agua.detectada
    escribir_escenario(ruta, "agua")
    cambio = t0 + timedelta(minutes=30)
    assert not sondas.leer_ciclo(cambio).agua.detectada          # minuto 0 del escenario
    assert sondas.leer_ciclo(cambio + timedelta(minutes=3)).agua.detectada


def test_campana_registra_una_lectura_por_minuto_y_la_falla_del_aire(tmp_path):
    cfg = config_demo(_por_defecto(str(tmp_path / "demo.db")))
    hasta = datetime(2026, 12, 11, 15, 0, tzinfo=UTC)
    n = generar_campana(cfg, dias=2, hasta=hasta)
    assert n == 2 * 24 * 60
    db = BaseDatos(cfg.base_datos, solo_lectura=True)
    try:
        niveles = {e["nivel_nuevo"] for e in db.eventos(500)}
    finally:
        db.cerrar()
    assert Nivel.CRITICO.name in niveles  # la falla del aire acondicionado del día 1 llega a crítico


def test_campana_es_reproducible():
    inicio = datetime(2026, 12, 4, 12, 0, tzinfo=UTC)
    a = AdquisidorCampana(inicio).leer_ciclo(inicio + timedelta(hours=5))
    b = AdquisidorCampana(inicio).leer_ciclo(inicio + timedelta(hours=5))
    assert a.entrada.temperatura == b.entrada.temperatura


def test_panel_avisa_que_los_datos_son_simulados(tmp_path):
    cfg = config_demo(_por_defecto(str(tmp_path / "demo.db")))
    generar_campana(cfg, dias=0.05, hasta=datetime.now(UTC))
    escribir_escenario(ruta_control(cfg.base_datos), "calentamiento")
    cliente = crear_app(cfg).test_client()
    estado = cliente.get("/api/estado").get_json()
    assert estado["simulado"] is True
    assert estado["escenario"] == "calentamiento"
