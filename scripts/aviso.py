"""Envía a Lu los avisos programados por ntfy. Lo ejecuta GitHub Actions."""
import datetime as dt, json, os, sys, urllib.request

TOPIC = 'viajelu-d86486d710da-h'
PAGE = 'https://hectorjacob.github.io/viaje-lu/'
LIMA = dt.timezone(dt.timedelta(hours=-5))
MESES = {12: 'diciembre', 1: 'enero'}

def send(title, body, tags):
    data = json.dumps({'topic': TOPIC, 'title': title, 'message': body, 'tags': tags.split(','), 'click': PAGE}).encode()
    req = urllib.request.Request('https://ntfy.sh/', data=data, method='POST', headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=20) as r:
        print(r.status, title)

def main():
    kind = (sys.argv[1] if len(sys.argv) > 1 else os.environ.get('KIND', '')) or 'auto'
    now = dt.datetime.now(LIMA)
    if kind == 'auto':
        kind = 'aeropuerto' if (now.month, now.day, now.hour) == (1, 7, 8) else \
               'aterrizaje' if (now.month, now.day) == (1, 7) and now.hour >= 18 else 'ventana'
    if kind == 'ventana':
        d = now.date()
        if not (dt.date(2026, 12, 28) <= d <= dt.date(2027, 1, 7)):
            print('Fuera del período de ventanas', d); return
        extra = ' Hoy es el día ✈️' if d == dt.date(2027, 1, 7) else ''
        send('Se abrió una ventana nueva 💌', f'La ventana del {d.day} de {MESES[d.month]} ya está abierta.{extra}', 'aviso,love_letter')
    elif kind == 'aeropuerto':
        send('Hoy vuelas hacia mí ✈️', 'Tu lista para el aeropuerto ya está abierta. Ve marcando cada paso.', 'aviso,airplane')
    elif kind == 'aterrizaje':
        send('Bienvenida a Chile 🇨🇱', 'Ya se abrió tu lista para el aterrizaje. Te espero en llegadas.', 'aviso,heart')
    elif kind == 'prueba':
        send('Prueba de avisos', 'Esto es una prueba desde GitHub. Todo funciona 💌', 'aviso')

main()
