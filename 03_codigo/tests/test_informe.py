"""El informe de resultados finales se genera desde los reportes, sin cifras escritas a mano."""

import json

from seguridad_ciudadana.formato import fmt
from seguridad_ciudadana.servicios.informe import generar_informe


def test_informe_contiene_todas_las_secciones(bd_real, tmp_path):
    texto = generar_informe(bd_real, tmp_path / "informe.md").read_text(encoding="utf-8")
    for seccion in range(1, 12):
        assert f"## {seccion}. " in texto
    for hipotesis in ("### H1:", "### HE1:", "### HE2:"):
        assert hipotesis in texto


def test_informe_usa_las_cifras_de_los_reportes(bd_real, tmp_path):
    texto = generar_informe(bd_real, tmp_path / "informe.md").read_text(encoding="utf-8")
    metricas = json.loads((bd_real.rutas.reportes / "metricas_modelos.json").read_text(encoding="utf-8"))
    for datos in metricas["modelos"].values():
        assert fmt(datos["test"]["macro_f1"], 3) in texto
    verificacion = json.loads((bd_real.rutas.reportes / "verificacion_construccion.json").read_text(encoding="utf-8"))
    assert fmt(verificacion["filas_tabla"]["obtenido"]) in texto


def test_informe_respeta_el_destino(bd_real, tmp_path):
    destino = tmp_path / "otro.md"
    assert generar_informe(bd_real, destino) == destino
    assert destino.exists()
