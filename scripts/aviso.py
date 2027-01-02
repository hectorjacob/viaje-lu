"""Programa en ntfy los avisos para Lu. Lo ejecuta GitHub Actions cada pocas horas.

GitHub a veces ejecuta los cron con horas de atraso, así que en vez de enviar el
aviso en el momento, este script lo deja programado en ntfy (que acepta hasta
3 días de anticipación) para que llegue a la hora exacta.
"""
import datetime as dt, json, sys, time, urllib.request, urllib.error

TOPIC = 'viajelu-d86486d710da-h'
PAGE = 'https://hectorjacob.github.io/viaje-lu/'
UTC = dt.timezone.utc
MESES = {12: 'diciembre', 1: 'enero'}

def eventos():
    ev = []
    d = dt.date(2026, 12, 28)
    while d <= dt.date(2027, 1, 7):
        at = dt.datetime(d.year, d.month, d.day, 5, 0, tzinfo=UTC)  # medianoche de Lima
        extra = ' Hoy es el día ✈️' if d == dt.date(2027, 1, 7) else ''
        ev.append((f'w{d:%Y%m%d}', at, 'Se abrió una ventana nueva 💌',
                   f'La ventana del {d.day} de {MESES[d.month]} ya está abierta.{extra}', ['aviso', 'love_letter']))
        d += dt.timedelta(days=1)
    ev.append(('aeropuerto', dt.datetime(2027, 1, 7, 13, 0, tzinfo=UTC), 'Hoy vuelas hacia mí ✈️',
               'Tu lista para el aeropuerto ya está abierta. Ve marcando cada paso.', ['aviso', 'airplane']))
    ev.append(('aterrizaje', dt.datetime(2027, 1, 7, 23, 43, tzinfo=UTC), 'Bienvenida a Chile 🇨🇱',
               'Ya se abrió tu lista para el aterrizaje. Te espero en llegadas.', ['aviso', 'heart']))
    return ev

def http(req, tries=6):
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, r.read().decode()
        except urllib.error.HTTPError as e:
            if e.code == 429 and i < tries - 1:
                wait = 30 * (i + 1); print(f'429, reintento en {wait}s'); time.sleep(wait); continue
            raise

def existentes():
    """Etiquetas de los avisos ya enviados o ya programados."""
    _, body = http(urllib.request.Request(f'https://ntfy.sh/{TOPIC}/json?poll=1&since=all&sched=1'))
    tags = set()
    for line in body.splitlines():
        try: m = json.loads(line)
        except ValueError: continue
        tags.update(m.get('tags') or [])
    return tags

def publicar(key, title, body, tags, at=None):
    data = {'topic': TOPIC, 'title': title, 'message': body, 'tags': tags + [key], 'click': PAGE}
    if at: data['delay'] = str(int(at.timestamp()))
    req = urllib.request.Request('https://ntfy.sh/', data=json.dumps(data).encode(), method='POST',
                                 headers={'Content-Type': 'application/json'})
    print(http(req)[0], key, title, f'programado para {at:%Y-%m-%d %H:%M} UTC' if at else 'enviado ahora')

def main():
    if len(sys.argv) > 1 and sys.argv[1] == 'prueba':
        return publicar('prueba', 'Prueba de avisos', 'Esto es una prueba desde GitHub. Todo funciona 💌', ['aviso'])
    now = dt.datetime.now(UTC)
    ya = existentes()
    for key, at, title, body, tags in eventos():
        if key in ya: continue
        if now < at <= now + dt.timedelta(days=2, hours=20):
            publicar(key, title, body, tags, at)          # queda programado en ntfy
        elif at <= now < at + dt.timedelta(hours=10):
            publicar(key, title, body, tags)              # se pasó la hora: se envía ya
    print('Listo')

main()
