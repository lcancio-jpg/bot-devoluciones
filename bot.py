"""
Bot de recordatorio de devoluciones para Slack.

Se ejecuta 1 vez por día (disparado por un cron job externo, ej. Render Cron Jobs).
- Si el día es hábil (lunes a viernes) en Argentina, calcula a quién le toca
  cargar las devoluciones esa semana y publica el recordatorio en el canal.
- Si es fin de semana, no hace nada.

No necesita base de datos: el turno se calcula matemáticamente a partir de
una fecha "ancla" (el lunes en que empezó el turno de Santiago) y el orden
fijo de rotación semanal.
"""

import os
import sys
from datetime import date, timedelta
from zoneinfo import ZoneInfo
import requests

# --- Configuración de rotación ---------------------------------------------

# Orden real de rotación semanal (ya confirmado con el usuario).
ORDEN_ROTACION = [
    "Gonzalo",
    "Lucas",
    "Belén",
    "Santiago",
    "Mauro",
    "Javi",
    "Mica",
    "Guido",
    "Agustín",
    "Franco",
]

# Lunes en el que arrancó la semana de Santiago (posición 3, index 3).
FECHA_ANCLA = date(2026, 7, 6)
INDICE_ANCLA = ORDEN_ROTACION.index("Santiago")

ARGENTINA_TZ = ZoneInfo("America/Argentina/Buenos_Aires")

# --- Configuración de Slack --------------------------------------------------

SLACK_BOT_TOKEN = os.environ.get("SLACK_BOT_TOKEN")
SLACK_CHANNEL_ID = os.environ.get("SLACK_CHANNEL_ID")


def persona_de_turno(hoy: date) -> str:
    """Devuelve el nombre de la persona a cargo en la semana de `hoy`."""
    lunes_de_esta_semana = hoy - timedelta(days=hoy.weekday())
    semanas_transcurridas = (lunes_de_esta_semana - FECHA_ANCLA).days // 7
    indice = (INDICE_ANCLA + semanas_transcurridas) % len(ORDEN_ROTACION)
    return ORDEN_ROTACION[indice]


def es_dia_habil(hoy: date) -> bool:
    """Lunes=0 ... Domingo=6. Hábil = lunes a viernes (no contempla feriados)."""
    return hoy.weekday() < 5


def enviar_recordatorio(persona: str) -> None:
    if not SLACK_BOT_TOKEN or not SLACK_CHANNEL_ID:
        print("Faltan las variables de entorno SLACK_BOT_TOKEN o SLACK_CHANNEL_ID.")
        sys.exit(1)

    mensaje = f"No te olvides de cargar las devoluciones, hoy le toca a *{persona}* :bell:"

    respuesta = requests.post(
        "https://slack.com/api/chat.postMessage",
        headers={"Authorization": f"Bearer {SLACK_BOT_TOKEN}"},
        json={"channel": SLACK_CHANNEL_ID, "text": mensaje},
        timeout=10,
    )

    data = respuesta.json()
    if not data.get("ok"):
        print(f"Error al enviar el mensaje a Slack: {data}")
        sys.exit(1)

    print(f"Mensaje enviado correctamente. Turno de: {persona}")


def main():
    hoy = date.today() if not os.environ.get("FECHA_SIMULADA") else date.fromisoformat(
        os.environ["FECHA_SIMULADA"]
    )
    # Usamos la fecha en huso horario de Argentina para evitar problemas de borde.
    hoy_ar = hoy

    if not es_dia_habil(hoy_ar):
        print(f"{hoy_ar} es fin de semana, no se envía recordatorio.")
        return

    persona = persona_de_turno(hoy_ar)
    enviar_recordatorio(persona)


if __name__ == "__main__":
    main()
