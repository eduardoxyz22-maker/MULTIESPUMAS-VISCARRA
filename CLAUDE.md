# MULTIESPUMAS VISCARRA — Dashboard de Ventas

Panel automático del pipeline de ventas de **MultiEspumas · Viscarra**, publicado en
GitHub Pages y actualizado desde **Kommo CRM** (cuenta `gerenciamultiespumasviscarra`).

Es un clon del panel de Heaven Colchones, adaptado a **otra cuenta de Kommo** y a
**otro embudo**. Misma mecánica: `generar.py` jala datos en vivo e inyecta
`window.PANEL_DATA` en `panel_template.html`.

## Arquitectura

- **`generar.py`** (stdlib pura): llama a la API de Kommo, calcula KPIs (conversión por
  cohorte, canales, ranking por vendedor, pipeline en Bs) y escribe `index.html`,
  `panel.html` y `panel_YYYY_MM.html`.
- **`panel_template.html`**: template React (JSX precompilado a `React.createElement`).
- **`.github/workflows/panel.yml`**: crons 14:00 y 21:00 UTC (10:00/17:00 Bolivia) +
  botón manual. El bot `viscarra-bot` commitea el HTML regenerado.

## Cuenta / credenciales Kommo

- Subdominio: **`gerenciamultiespumasviscarra`** (cuenta id 34486243)
- Pipeline objetivo: **`10989127`** ("Embudo de ventas", `is_main`)
- Token: **long-lived** de una integración privada. En CI vive como secret
  **`KOMMO_TOKEN_VISCARRA`** (NO en el código). Expira ~2027-12 (exp del JWT).
- Local: `generar.py` también lee el token del archivo **`.kommo_token`** (gitignored).

## Etapas del pipeline (10989127)

`Incoming leads` → `Nuevo Mensaje` → `Cotizacion enviada (Seguimiento)` → `Visita`
→ **`COMPRO`** (venta ganada) · `No responde - CANCELADO` · `Pedido cancelado – perdido`

- La etapa ganada es **"COMPRO"** (no "Compradores"). El clasificador incluye `"compro"`
  en la regla `compradores` — sin eso, el panel mostraría 0 ventas.
- No hay campo "Fecha contrato" → las ventas se cuentan por **etapa actual COMPRO** del
  mes (fallback del generador).

## Campos clave (por-lead)

- **Canal** (id 805818, select): TikTok, Meta, Instagram, Facebook, Referido, Recompra,
  CALLE/TRANSEUNTE. Se fuerza este id como `source_field` (evita que `utm_*` lo pise).
- **Sucursal** (id 641860, select): Calle Charcas, Av. Carmelo Ortiz, Av. Mutualista.
  A diferencia de Heaven, la sucursal es **por lead** (no se deduce del vendedor).
- **Valor Venta** (id 802671, numeric) y **Productos Vendido** (id 802669) existen, pero
  el monto principal sale del campo estándar `price` del lead.

## Vendedores (equipo activo)

- **Fernando Peinado Charcas** (id 13129427) → Calle Charcas
- **Mauricio Merida** (id 15141820) → Av. Mutualista
- **Juan Pablo** (id **13073611**) → Av. Carmelo Ortiz

Definidos en `VENDOR_CFG` de `generar.py` (color, iniciales, metas reales de MONTO:
`metaMin` mínima y `metaMonto` objetivo, en Bs).

⚠️ **Juan Pablo = user id 13073611.** El NOMBRE de esa cuenta en Kommo es editable y ya
lo cambiaron varias veces (`Alberto Pareja` → `FERNANDO` → `JUAN PABLO`), lo que rompía
su nombre/metas/color en el panel y hacía aparecer **"dos Fernando"**. Por eso el rename
es **por ID** (`USER_RENAME_ID = {13073611: "Juan Pablo"}`, prioritario sobre el de
por-nombre `USER_RENAME`). No lo cambies a por-nombre: aunque en Kommo le pongan
cualquier cosa, el panel debe seguir mostrando "Juan Pablo".

## Moneda

**Bs (Boliviano).** `PANEL_CURRENCY=Bs`. El template ya rotula "Bs". Si la cuenta cambia
de moneda, ajustar `PANEL_CURRENCY` (y las etiquetas estáticas del template).

## 📣 De qué anuncio vienen los leads y las ventas (23/12/2026)

Dueño: *«para que el panel refleje de dónde vienen las compras o qué anuncio»* y, con el enlace de este dashboard, *«yo hablaba verlo acá también»*.
Tarjeta «¿De qué anuncio vienen las ventas?» en el Resumen (`AnunciosCard`, `D.anuncios` ← `build_anuncios`): leads, ventas, cierre y Bs por anuncio.
- ⚠️ Manda el **número** del anuncio (campo de sistema `META_AD_ID`), no el texto «Anuncio Origen» del flujo de Kommo (tenía dos nombres cambiados). El
  nombre sale de `ANUNCIOS` (Meta Ads); la MISMA lista está en `ANV_NOMBRES` de `pedidos.html` (repo MULTIESPUMAS): un anuncio nuevo va en las dos.
- Las ventas son las del dashboard (`won`). Sin anuncio en su lead, vale el de otro lead del mismo contacto, solo si entró antes de la venta.
- 🤝 **Cierres, montos y ventas por anuncio = los del panel de pedidos** (23/12, dueño: *«debe coincidir»*): `ventas_panel.py` (al generar) y `ventas-panel.js` (al abrir la
  página) piden `ventasTablero` al Apps Script del panel. El MISMO par de archivos está en el repo MULTIESPUMAS: un cambio va en los dos. Si el panel no contesta, quedan
  los de Kommo. `node tests/test_ventas_panel.js`.
- 🙈 La tarjeta «Productos vendidos» se sacó del Resumen (dueño, 23/12: *«ya no me sirve, lo tenemos en el panel»*); los datos (`productos`) se siguen armando.
- Kommo guarda el número desde la semana del 02/11/2026. Página PÚBLICA: nunca un cliente. `python3 tests/test_anuncios.py` (10).

## Para actualizar manualmente

GitHub → Actions → **Generar Panel Viscarra** → **Run workflow** (month/year vacíos = mes
en curso). El botón "Actualizar" del dashboard solo recarga la página.

## 🎃 Tema de Halloween (03/10/2026, pedido del dueño)

Clase `tema-halloween` en `<html>` SOLO en octubre con la fecha de Bolivia (script de una línea al final del `<head>` de
`panel_template.html`); se apaga sola el 1/11 y vuelve cada octubre. Solo CSS: la caja de la marca de noche (MULTI en
blanco, 🎃, telaraña) y el ítem elegido del menú en morado. Es el mismo bloque que el panel de Heaven (repo MULTIESPUMAS,
bitácora §4hm), con los ajustes para la marca en TEXTO. `tests/test_halloween.js`.
**Risa de bruja** (03/10, mismo pedido): `halloween-risa.mp3` = el archivo que mandó el dueño, ENTERO y tal cual (9,6 s, tres
risas, 230 KB, en la raíz del repo; dueño: «mejor no la recortes, que suene entera»). Suena con el PRIMER toque, clic o tecla
después de abrir la página (los navegadores no dejan sonar al abrir), una vez por apertura y sin tope por día. Solo con el tema
prendido. Es el mismo bloque que en el repo MULTIESPUMAS (bitácora §4hm). 🚫 No recortar el MP3 por cuadros desde el medio: el
recorte que se publicó primero sonaba en la compu y en el iPad NO (Safari rechaza un cuadro que depende de los anteriores).
⚠️ Si se cambia el archivo, subir el `?v=` de `hwRisaArchivo` en `panel_template.html` (hoy `?v=2`).

## 🎄 Tema de Navidad (27/10/2026, el mismo pedido que el panel de Heaven: «arranca»)

Clase `tema-navidad` en `<html>` SOLO en diciembre con la fecha de Bolivia (el mismo script de Halloween, al final del `<head>` de
`panel_template.html`); se apaga sola el 1/1 y vuelve cada diciembre. Solo CSS: la caja de la marca de pino con una guirnalda de luces
que titilan, el 🎄 y el ítem elegido del menú en verde. Es el mismo bloque que el dashboard de Heaven (repo MULTIESPUMAS, bitácora §4nc),
con los ajustes de la marca en TEXTO (MULTI en blanco, el 🎄 a la derecha), como Halloween. Sin sonido. `tests/test_navidad.js`.

## Reglas de oro / gotchas

- En **Windows** correr con `PYTHONUTF8=1` (la consola cp1252 no imprime los emojis del
  script). En CI (Linux) no hace falta, pero el workflow lo pone igual.
- NO pushear a `main` mientras el workflow corre (el push del bot puede fallar).
- Validar `generar.py` con `python -m py_compile` antes de pushear, y correr los tests:
  `python3 tests/test_duplicados.py` (detector de duplicados) y `node tests/test_paneldup.js`
  (la tabla como se ve en el panel). Todo test nuevo va en `tests/` y se commitea con el cambio.
- El token es como la contraseña del CRM: nunca commitear `.kommo_token`.
