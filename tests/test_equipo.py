"""La sección «Equipo»: los nombres viven en un solo archivo y la documentación coincide con él."""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.api.app import crear_app
from src.config import VERSION_APP

RAIZ = Path(__file__).resolve().parent.parent
ARCHIVO = RAIZ / "src" / "view" / "datos" / "equipo.json"

# Orden y ortografía exactos que pidió el equipo (sin cambiar acentos: «Diaz», «Angel»).
NOMBRES_ESPERADOS = [
    "Marco Aurelio Tamez Robles",
    "Claudia Vanessa Hermosillo Diaz",
    "René Emiliano Cano Fuentes",
    "Alan Yael García Velázquez",
    "José Luis Socorro Martínez",
    "José Angel Vargas Carranza",
]
INSTITUCION = "Tecnológico de Monterrey, Campus Toluca"
PROGRAMA = "Ingeniería en Tecnologías Computacionales"
PROYECTO = "Predicción de Movimiento del Sargazo (PMS)"


@pytest.fixture(scope="module")
def datos() -> dict:
    return json.loads(ARCHIVO.read_text(encoding="utf-8"))


def test_el_archivo_tiene_los_seis_integrantes_en_orden(datos):
    assert datos["integrantes"] == NOMBRES_ESPERADOS
    assert datos["equipo"] == 2 and datos["proyecto"] == PROYECTO
    assert datos["institucion"] == INSTITUCION and datos["programa"] == PROGRAMA


def test_los_nombres_estan_limpios(datos):
    nombres = datos["integrantes"]
    assert len(set(nombres)) == len(nombres) == 6
    for n in nombres:
        assert n == n.strip() and "  " not in n
        assert unicodedata.is_normalized("NFC", n), f"{n!r} no está en NFC (acento descompuesto)"


def test_la_api_sirve_el_archivo_en_utf8(semar, tmp_path, datos):
    cliente = TestClient(crear_app(semar, tmp_path / "sims"))
    r = cliente.get("/static/datos/equipo.json")
    assert r.status_code == 200 and r.json() == datos
    assert "René" in r.content.decode("utf-8"), "el archivo debe salir en UTF-8"


def test_el_codigo_de_la_interfaz_no_repite_los_nombres(datos):
    """Una sola fuente: ni el HTML, ni el JS, ni el CSS llevan los nombres."""
    archivos = [RAIZ / "src" / "view" / "index.html", *(RAIZ / "src" / "view" / "js").glob("*.js"),
                *(RAIZ / "src" / "view" / "css").glob("*.css")]
    for archivo in archivos:
        texto = archivo.read_text(encoding="utf-8")
        for nombre in datos["integrantes"]:
            assert nombre not in texto, f"{archivo.name} repite «{nombre}»; debe leerse de equipo.json"


def test_el_readme_tiene_la_seccion_equipo_igual_al_archivo(datos):
    readme = (RAIZ / "README.md").read_text(encoding="utf-8")
    m = re.search(r"^## Equipo\n(.*?)(?=^## |\Z)", readme, re.S | re.M)
    assert m, "falta la sección «## Equipo» en el README"
    seccion = m.group(1)
    assert f"Equipo {datos['equipo']} — {datos['proyecto']}" in seccion
    assert datos["institucion"] in seccion and datos["programa"] in seccion
    en_lista = re.findall(r"^\d+\. (.+)$", seccion, re.M)
    assert en_lista == datos["integrantes"]


def test_la_version_coincide_en_config_readme_y_changelog():
    assert VERSION_APP == "0.5.2"
    readme = (RAIZ / "README.md").read_text(encoding="utf-8")
    assert readme.splitlines()[2].startswith(f"**v{VERSION_APP} ")
    cambios = (RAIZ / "CHANGELOG.md").read_text(encoding="utf-8")
    primera = re.search(r"^## \[?(\d+\.\d+\.\d+)", cambios, re.M)
    assert primera and primera.group(1) == VERSION_APP
