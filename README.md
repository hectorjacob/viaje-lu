# Reencuentro en Chile <3

Página para el viaje de Lu, de Lima a Santiago, el 7 de enero de 2027 (vuelo JA7735).

- `index.html`: la página completa.
- `sw.js`: guarda la página en el teléfono para que funcione en modo avión. **Si cambias cualquier archivo, sube la versión (`lu-v15` → `lu-v16`, etc.) en `sw.js` y en `index.html`.**
- `.github/workflows/avisos.yml` y `scripts/aviso.py`: avisos programados (ventanas diarias y listas del día del viaje), enviados por ntfy.

## Canales de ntfy

- Lu se suscribe a `viajelu-d86486d710da-h`: ahí llegan tus notas de "Mientras tanto, en Machalí" y los avisos programados.
- Héctor se suscribe a `viajelu-d86486d710da-lu`: ahí llegan las marcas de Lu.

## Probar

Abre la página con `#prueba` al final de la dirección para ver el panel que permite saltar a cualquier momento del viaje.

## Guardado cifrado

- `notas.json`: notas de Héctor y actividad de Lu, cada una cifrada con la clave de la adivinanza.
- `token.enc`: token de GitHub cifrado con la misma clave. Lo crea el panel de Héctor; nunca se guarda en texto legible.
