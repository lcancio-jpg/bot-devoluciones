# Bot de recordatorio de devoluciones

Envía todos los días hábiles a las 16:00 (hora Argentina) el mensaje:

> No te olvides de cargar las devoluciones, hoy le toca a **[persona]**

La persona a cargo rota semanalmente según este orden (ya confirmado):

`Gonzalo → Lucas → Belén → Santiago → Mauro → Javi → Mica → Guido → Agustín → Franco → (vuelve a Gonzalo)`

El script no usa base de datos: calcula el turno matemáticamente a partir de una
fecha ancla (lunes 06/07/2026 = semana de Santiago).

---

## 1. Crear la app de Slack

1. Andá a https://api.slack.com/apps → **Create New App** → **From scratch**.
2. Ponele un nombre (ej. "Bot Devoluciones") y elegí tu workspace.
3. En el menú lateral, andá a **OAuth & Permissions**.
4. En **Scopes → Bot Token Scopes**, agregá:
   - `chat:write` (para poder escribir mensajes)
   - `channels:join` (opcional, para que el bot se una solo a canales públicos)
5. Arriba de la misma página, click en **Install to Workspace** y autorizá.
6. Copiá el **Bot User OAuth Token** (empieza con `xoxb-...`). Esto es tu `SLACK_BOT_TOKEN`.

## 2. Unir el bot al canal

- Si el canal es **público**: escribí en el canal `/invite @NombreDelBot`.
- Si es **privado**: también hace falta invitarlo manualmente igual (`/invite @NombreDelBot`), un bot no puede unirse solo a canales privados.

## 3. Obtener el Channel ID

1. Abrí el canal en Slack (versión web o de escritorio).
2. Click en el nombre del canal arriba → al final del panel que se abre vas a ver el **Channel ID** (empieza con `C...`).
3. Ese valor es tu `SLACK_CHANNEL_ID`.

## 4. Subir el proyecto a GitHub

Este proyecto necesita estar en un repo de GitHub (o GitLab) para que Render lo pueda desplegar.

```bash
cd slack-bot
git init
git add .
git commit -m "Bot recordatorio devoluciones"
# Crear un repo nuevo en GitHub y luego:
git remote add origin https://github.com/TU_USUARIO/TU_REPO.git
git push -u origin main
```

## 5. Desplegar en Render (gratis)

1. Andá a https://dashboard.render.com → **New** → **Blueprint**.
2. Conectá tu repo de GitHub (el que acabás de crear).
3. Render va a detectar el archivo `render.yaml` incluido acá y va a crear
   automáticamente un **Cron Job** llamado `recordatorio-devoluciones`,
   programado para correr todos los días a las 19:00 UTC (16:00 Argentina).
4. Cuando te pida las variables de entorno, cargá:
   - `SLACK_BOT_TOKEN` → el token `xoxb-...` del paso 1.
   - `SLACK_CHANNEL_ID` → el ID del canal del paso 3.
5. Listo. El cron corre todos los días; el script mismo detecta si es fin de
   semana y no manda nada ese día.

> Nota: Argentina no tiene horario de verano desde 2009, así que el horario
> 19:00 UTC = 16:00 ART se mantiene fijo todo el año. No hace falta ajustar nada.

### Alternativa: Railway

Si preferís Railway en vez de Render, el mismo `bot.py` funciona igual:
1. Creá un servicio nuevo desde el repo.
2. Configuralo como **Cron Job** (Railway tiene esa opción en Settings → Cron Schedule) con `0 19 * * *`.
3. Comando de arranque: `python bot.py`.
4. Cargá las mismas variables de entorno (`SLACK_BOT_TOKEN`, `SLACK_CHANNEL_ID`).

## 6. Probar antes de desplegar (opcional)

Podés simular una fecha para ver qué mensaje mandaría sin esperar al cron:

```bash
pip install -r requirements.txt
FECHA_SIMULADA=2026-07-20 SLACK_BOT_TOKEN=xoxb-... SLACK_CHANNEL_ID=C0123456 python bot.py
```

## 7. Si algún día cambia el orden o hay que saltear a alguien

Editá la lista `ORDEN_ROTACION` en `bot.py` y, si hace falta "resetear" el
ancla (por ejemplo alguien se va del equipo), actualizá `FECHA_ANCLA` e
`INDICE_ANCLA` con la semana y persona correctas en ese momento.
