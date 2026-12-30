"""Carga la rutina de Jos adaptada a molestia de espalda baja y deficit.

Crea una rutina nueva y la activa; la anterior queda guardada, inactiva.
Idempotente por nombre: correrlo dos veces no duplica.

El token se lee del portapapeles, despues de una pausa para copiarlo, asi no
queda en pantalla ni en el historial de comandos.

Uso:
    python -m scripts.rutina_jos_espalda [--url https://app.jossfit.pro]
"""

import argparse
import re
import subprocess
import sys

from scripts.rutina_jos_6dias import _Cliente

NOMBRE = "Rutina 6 días – Cuidado de espalda + Funcional"
SPLIT = "6 días: Torso x4 / Funcional / Pierna x1"
OBJETIVO = "hypertrophy"
DESCANSA = [6]  # domingo

# (nombre en ingles, series, reps_min, reps_max, descanso_s, notas)
DIAS = [
    ("Espalda + Hombro", "back,shoulders", [
        ("Pull-Up", 3, 6, 10, 120, "Baja controlado, sin soltarte de golpe"),
        ("Machine Shoulder Press", 3, 8, 10, 120, "Espalda pegada al respaldo"),
        ("Machine Row", 3, 8, 12, 90, "Con apoyo en el pecho"),
        ("Lat Pulldown", 2, 10, 12, 90, None),
        ("Lateral Raise", 3, 12, 15, 60, None),
        ("Face Pull", 2, 15, 15, 60, None),
        ("Steady State Cardio", 1, 15, 20, 0, "15-20 min de caminata suave"),
    ]),
    ("Pecho + Brazo", "chest,biceps,triceps,abs", [
        ("Incline Dumbbell Press", 3, 6, 10, 120, "Pide que te pasen las mancuernas"),
        ("Machine Chest Press", 3, 8, 10, 120, None),
        ("Pec Deck", 2, 12, 15, 60, None),
        ("Preacher Curl", 3, 8, 12, 60, None),
        ("Incline Dumbbell Curl", 2, 10, 12, 60, None),
        ("Rope Pushdown", 3, 10, 15, 60, None),
        ("Tricep Machine", 2, 10, 12, 60, None),
        ("Dead Bug", 3, 6, 8, 45, "6-8 por lado, espalda baja pegada al piso"),
        ("Steady State Cardio", 1, 15, 20, 0, "15-20 min de caminata suave"),
    ]),
    ("Funcional Full Body", "full_body", [
        ("Steady State Cardio", 1, 5, 5, 0, "5 min de caminata para calentar"),
        ("Step Up", 3, 8, 10, 30, "Circuito. 8-10 por pierna, sin peso, cajón bajo. Si molesta, sáltalo"),
        ("Push-Up", 3, 10, 12, 30, "Circuito. Inclinadas si te molesta"),
        ("Chest Supported Row", 3, 12, 12, 30, "Circuito. Ligero"),
        ("Glute Bridge", 3, 12, 15, 30, "Circuito. Sin peso"),
        ("Lateral Raise", 3, 12, 15, 30, "Circuito. Ligero"),
        ("Pallof Press", 3, 10, 10, 30, "Circuito. 10 por lado, sin girar"),
        ("Dead Bug", 3, 6, 8, 90, "Circuito. 6-8 por lado. Descansa 90 s y repite la ronda"),
        ("LISS Cardio", 1, 10, 10, 0, "10 min de caminata a paso ligero"),
    ]),
    ("Espalda + Hombro", "back,shoulders", [
        ("Close Grip Lat Pulldown", 3, 8, 12, 120, "Agarre neutro o cerrado"),
        ("Machine Shoulder Press", 3, 10, 12, 90, "Espalda pegada al respaldo"),
        ("Chest Supported Row", 3, 8, 12, 90, "O remo en máquina"),
        ("Cable Lateral Raise", 3, 12, 15, 60, None),
        ("Rear Delt Machine", 3, 15, 15, 60, None),
        ("Wrist Curl", 2, 15, 20, 45, "Sentado, antebrazos apoyados"),
        ("Steady State Cardio", 1, 15, 20, 0, "15-20 min de caminata suave"),
    ]),
    ("Pecho + Brazo", "chest,biceps,triceps,abs", [
        ("Dumbbell Bench Press", 3, 8, 10, 120, "Plano. Pide que te pasen las mancuernas"),
        ("Machine Chest Press", 3, 8, 12, 90, "Inclinado"),
        ("Pec Deck", 2, 10, 15, 60, None),
        ("Preacher Curl", 3, 10, 12, 60, None),
        ("Bayesian Curl", 2, 12, 15, 60, "Curl en polea, sin arquear la espalda"),
        ("Rope Pushdown", 3, 10, 12, 60, None),
        ("Single Arm Pushdown", 2, 12, 15, 60, "A una mano en polea"),
        ("Plank", 3, 20, 40, 45, "20-40 segundos"),
        ("Pallof Press", 2, 10, 12, 45, "10-12 por lado"),
        ("Steady State Cardio", 1, 15, 20, 0, "15-20 min de caminata suave"),
    ]),
    ("Pierna Completa", "quadriceps,hamstrings,glutes,calves", [
        ("Seated Leg Curl", 3, 10, 12, 90, "Haz este día solo si ya te levantas casi sin dolor; si no, repite el funcional"),
        ("Leg Press", 2, 12, 15, 120, "Ligera, recorrido corto, cadera pegada. Si molesta, quítala"),
        ("Leg Extension", 3, 12, 15, 60, None),
        ("Single Leg Glute Press", 2, 10, 12, 90, "10-12 por pierna, ligera. Si molesta, quítala"),
        ("Hip Abduction Machine", 3, 15, 20, 60, None),
        ("Seated Calf Raise", 3, 12, 15, 60, None),
        ("Dead Bug", 3, 6, 8, 45, "6-8 por lado"),
        ("LISS Cardio", 1, 10, 15, 0, "10-15 min de caminata suave"),
    ]),
]


def construir_payload(catalogo):
    """Cuerpo de POST /routines; KeyError con todos los que falten."""
    faltantes = sorted({e[0] for _, _, ejs in DIAS for e in ejs} - set(catalogo))
    if faltantes:
        raise KeyError(f"Faltan en el catalogo: {', '.join(faltantes)}")
    return {
        "name": NOMBRE,
        "split_type": SPLIT,
        "objective": OBJETIVO,
        "days_per_week": len(DIAS),
        "days": [
            {
                "day_number": n,
                "name": nombre,
                "focus": foco,
                "exercises": [
                    {
                        "exercise_id": catalogo[ej],
                        "order": orden,
                        "sets": series,
                        "reps_min": rmin,
                        "reps_max": rmax,
                        "rest_seconds": descanso,
                        "notes": notas,
                    }
                    for orden, (ej, series, rmin, rmax, descanso, notas) in enumerate(ejs, 1)
                ],
            }
            for n, (nombre, foco, ejs) in enumerate(DIAS, 1)
        ],
    }


def _ok(res, accion):
    if res.status_code not in (200, 201):
        raise RuntimeError(f"No se pudo {accion}: {res.status_code} {res.text}")
    return res.json()


def cargar(http):
    """Crea la rutina si no existe, marca el domingo y la deja activa."""
    existentes = _ok(http.get("/routines"), "leer las rutinas")
    rutina = next((r for r in existentes if r["name"] == NOMBRE), None)
    creada = rutina is None
    if creada:
        catalogo = {e["name"]: e["id"] for e in _ok(http.get("/exercises"), "leer el catalogo")}
        rutina = _ok(http.post("/routines", json=construir_payload(catalogo)), "crear la rutina")
    rid = rutina["id"]
    _ok(http.put(f"/routines/{rid}/schedule", json={"rest_weekdays": DESCANSA}), "marcar el descanso")
    _ok(http.put(f"/routines/{rid}/activate"), "activar la rutina")
    return {"creada": creada, "routine_id": rid}


def es_jwt(texto):
    return re.fullmatch(r"[A-Za-z0-9_-]+(\.[A-Za-z0-9_-]+){2}", texto) is not None


def _pedir_token():
    """Espera a que se copie el token y lo lee, sin mostrarlo nunca."""
    while True:
        input("Copia el token en el navegador y luego presiona Enter aqui... ")
        texto = subprocess.run(
            ["powershell", "-NoProfile", "-Command", "Get-Clipboard -Raw"],
            capture_output=True, text=True, errors="replace",
        ).stdout.strip()
        if es_jwt(texto):
            return texto
        print("Lo copiado no es un token. Intenta de nuevo (Ctrl+C para salir).")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--url", default="https://app.jossfit.pro")
    args = ap.parse_args()
    http = _Cliente(args.url, _pedir_token())
    res = cargar(http)
    rutina = _ok(http.get(f"/routines/{res['routine_id']}"), "verificar la rutina")
    print(f"{'Creada' if res['creada'] else 'Ya existia'}: id {rutina['id']}, activa={rutina['is_active']}")
    for d in sorted(rutina["days"], key=lambda d: d["day_number"]):
        print(f"  {d['day_number']}. {d['name']}: {len(d['exercises'])} ejercicios")
    return 0


if __name__ == "__main__":
    sys.exit(main())
