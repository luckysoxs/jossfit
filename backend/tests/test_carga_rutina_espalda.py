from scripts import rutina_jos_6dias as anterior
from scripts.rutina_jos_espalda import DIAS, NOMBRE, SPLIT, cargar, es_jwt
from tests.test_carga_rutina_jos import catalogo_completo, http  # noqa: F401


def test_crea_activa_y_conserva_la_anterior(http):  # noqa: F811
    vieja = anterior.cargar(http)["routine_id"]
    nueva = cargar(http)["routine_id"]

    rutina = http.get(f"/routines/{nueva}").json()
    assert rutina["is_active"] is True
    assert rutina["rest_weekdays"] == [6]
    dias = sorted(rutina["days"], key=lambda d: d["day_number"])
    for dia, (nombre, _, ejs) in zip(dias, DIAS, strict=True):
        assert dia["name"] == nombre
        reales = sorted(dia["exercises"], key=lambda e: e["order"])
        assert [(e["sets"], e["reps_min"], e["reps_max"], e["rest_seconds"], e["notes"]) for e in reales] == [e[1:] for e in ejs]

    guardada = http.get(f"/routines/{vieja}").json()
    assert guardada["is_active"] is False
    assert len(guardada["days"]) == 6


def test_no_duplica(http):  # noqa: F811
    assert cargar(http)["routine_id"] == cargar(http)["routine_id"]
    assert [r["name"] for r in http.get("/routines").json()].count(NOMBRE) == 1


def test_caben_en_sus_columnas():
    assert len(NOMBRE) <= 100
    assert len(SPLIT) <= 50


def test_distingue_un_token_de_otro_texto():
    assert es_jwt("eyJhbGci.eyJzdWIi.abc-_123")
    assert not es_jwt("python -m scripts.rutina_jos_espalda")
    assert not es_jwt("null")
    assert not es_jwt("")
