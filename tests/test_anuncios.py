"""📣 De qué anuncio vienen los leads y las ventas (23/12/2026). `build_anuncios` de generar.py con datos INVENTADOS.
Cuida: manda el NÚMERO del anuncio (no el texto del flujo); la venta sin anuncio usa el de otro lead del mismo contacto, solo de antes de la
venta; los del mismo nombre van juntos; las filas suman los leads y las ventas del mes; ningún cliente sale en los datos.
Se corre:  python3 tests/test_anuncios.py   (desde la raíz del repo)"""
import json, os, sys
os.environ.setdefault("KOMMO_TOKEN_VISCARRA", "inventado")
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, RAIZ); os.chdir(RAIZ); sys.argv = ["x"]
import generar as g
bien = mal = 0
def chk(t, ok, e=""):
    global bien, mal
    bien += bool(ok); mal += not ok; print("✓" if ok else "✗", t, "" if ok else e)
TOP, DIEZ, C1, C2, NUE = "120243930013970262", "120241402659340262", "120251723081080262", "120251826435710262", "120299999999990262"
def L(i, cre, ad="", nom="", ct=None, price=0, con=None, u=1):
    cf = ([{"field_id": 1, "field_code": "META_AD_ID", "field_name": "Meta Ads ID del anuncio", "values": [{"value": ad}]}] if ad else []) + \
         ([{"field_id": 2, "field_name": "Anuncio Origen", "values": [{"value": nom}]}] if nom else [])
    return {"id": i, "name": "CLIENTE SECRETO", "created_at": cre, "custom_fields_values": cf or None, "price": price, "responsible_user_id": u,
            "_contract_ts": con, "_embedded": {"contacts": [{"id": ct}] if ct else []}}
D = 86400
cur = [L(1, 10*D, TOP, "AdReel: Top 3 Colchones Sueña", 11, 1000, 12*D), L(2, 11*D, DIEZ, "AdPost: El descanso que soñabas", 12), L(3, 11*D, C1, ct=13),
       L(4, 11*D, C2, ct=14, price=500, con=12*D, u=2), L(5, 12*D, ct=15, price=700, con=12*D), L(6, 12*D, NUE, "Otro anuncio", 16), L(7, 12*D, ct=17, price=90, con=13*D)]
viejo = L(20, 2*D, ct=18, price=2000, con=12*D)
pool = cur + [viejo, L(21, 1*D, DIEZ, ct=18), L(22, 20*D, TOP, ct=18), L(23, 1*D, TOP, ct=15), L(24, 9*D, C1, ct=15)]
won = [cur[0], cur[3], cur[4], cur[6], viejo]
R = g.build_anuncios(cur, won, pool, {1: "Mauricio Merida", 2: "Fernando Peinado Charcas - X"})
I = {x["name"]: x for x in R["items"]}
chk("el paso 24 del flujo (nombre cambiado) sale con el nombre de Meta", I.get("AdReel: Solo tengo 10bs", {}).get("leads") == 1 and "AdPost: El descanso que soñabas" not in I, I)
chk("la venta sin anuncio toma el del mismo contacto, el último ANTES de la venta", I["AdReel: La calor no existe"]["ventas"] == 2 and I["AdReel: La calor no existe"]["bs"] == 1200, I)
chk("…y nunca uno posterior a la venta", I["AdReel: Solo tengo 10bs"]["ventas"] == 1 and I["AdReel: Solo tengo 10bs"]["bs"] == 2000, I)
chk("dos anuncios con el mismo nombre van juntos", I["AdReel: La calor no existe"]["ads"] == 2 and I["AdReel: La calor no existe"]["leads"] == 2, I)
chk("un anuncio que no está en la lista: «Anuncio nuevo»", "Anuncio nuevo …99990262" in I, list(I))
chk("suman los leads y las ventas del mes", sum(x["leads"] for x in R["items"]) + R["sin"]["leads"] == 7 == R["leads"] and sum(x["ventas"] for x in R["items"]) + R["sin"]["ventas"] == 5 == R["ventas"]
    and sum(x["bs"] for x in R["items"]) + R["sin"]["bs"] == 4290 == R["bs"], R)
chk("el cierre es de los leads del mes (una venta de un lead viejo no lo infla)", I["AdReel: Solo tengo 10bs"]["conv"] == 0 and I["AdReel: Top 3 Colchones Sueña"]["conv"] == 100, I)
chk("por vendedor, sin la sucursal", {"name": "Fernando Peinado Charcas", "leads": 1, "ventas": 1} in I["AdReel: La calor no existe"]["byV"], I)
chk("ningún cliente en los datos", "SECRETO" not in json.dumps(R))
chk("sin anuncios no revienta", g.build_anuncios([], [], [], {}) == {"items": [], "sin": {"leads": 0, "ventas": 0, "bs": 0}, "leads": 0, "ventas": 0, "bs": 0})
print(f"\n{bien} bien · {mal} mal"); sys.exit(1 if mal else 0)
