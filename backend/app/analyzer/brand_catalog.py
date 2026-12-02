"""Catálogo curado de referencias públicas para la heurística V0.6.
No es una lista de sitios seguros, no consulta DNS ni valida titularidad.
La cobertura es parcial; verificar nuevas referencias antes de agregarlas.
El ML lexical-v1 conserva sus constantes históricas en url_analyzer.py.
"""
from dataclasses import dataclass
import re

CATALOG_VERSION = "2026-12-02.1"
# (marca, alias de búsqueda, dominios de referencia).
BRAND_CATALOG = (
    # Comercio y pagos internacionales
    ("amazon", ("amazon",), ("amazon.com", "amazon.cl", "amazon.es", "amazon.co.uk", "amazon.de", "amazon.fr", "amazon.it", "amazon.ca", "amazon.com.mx", "amazon.com.br", "amazon.co.jp",)),
    ("aliexpress", ("aliexpress",), ("aliexpress.com",)),
    ("paypal", ("paypal",), ("paypal.com", "paypalobjects.com",)),
    ("mercadolibre", ("mercadolibre",), ("mercadolibre.cl", "mercadolibre.com", "mercadolibre.com.ar", "mercadolibre.com.mx", "mercadolibre.com.co", "mercadolibre.com.pe", "mercadolibre.com.uy", "mercadolibre.com.ec", "mercadolivre.com.br", "meli.la",)),
    ("mercadopago", ("mercadopago",), ("mercadopago.cl", "mercadopago.com", "mercadopago.com.ar", "mercadopago.com.mx", "mercadopago.com.co", "mercadopago.com.pe", "mercadopago.com.br",)),
    # Tecnología, redes y entretenimiento
    ("google", ("google",), ("google.com", "google.cl", "googleusercontent.com", "gstatic.com", "google.com.ar", "google.com.mx", "google.co.uk", "google.es",)),
    ("microsoft", ("microsoft",), ("microsoft.com", "microsoftonline.com", "live.com",)),
    ("apple", ("apple",), ("apple.com", "icloud.com",)),
    ("facebook", ("facebook",), ("facebook.com", "fb.com", "fbcdn.net",)),
    ("instagram", ("instagram",), ("instagram.com", "cdninstagram.com",)),
    ("whatsapp", ("whatsapp",), ("whatsapp.com", "whatsapp.net", "wa.me",)),
    ("tiktok", ("tiktok",), ("tiktok.com",)),
    ("youtube", ("youtube",), ("youtube.com", "youtu.be",)),
    ("netflix", ("netflix",), ("netflix.com",)),
    ("steam", ("steam", "steampowered", "steamcommunity",), ("steampowered.com", "steamcommunity.com",)),
    ("discord", ("discord",), ("discord.com", "discord.gg", "discordapp.com",)),
    ("spotify", ("spotify",), ("spotify.com",)),
    ("linkedin", ("linkedin",), ("linkedin.com",)),
    ("outlook", ("outlook", "hotmail",), ("outlook.com", "hotmail.com", "live.com", "microsoft.com", "microsoftonline.com",)),
    # Banca y pagos Chile
    ("bancoestado", ("bancoestado",), ("bancoestado.cl",)),
    ("bancochile", ("bancochile",), ("bancochile.cl",)),
    ("santander", ("santander",), ("santander.cl", "santander.com", "santander.es",)),
    ("bci", ("bci",), ("bci.cl",)),
    ("scotiabank", ("scotiabank", "scotiabankchile",), ("scotiabankchile.cl", "scotiabank.com",)),
    ("itau", ("itau",), ("itau.cl", "itau.com.br",)),
    ("bancofalabella", ("bancofalabella",), ("bancofalabella.cl",)),
    ("bancoripley", ("bancoripley",), ("bancoripley.cl",)),
    ("bancosecurity", ("bancosecurity",), ("bancosecurity.cl",)),
    ("bancoconsorcio", ("bancoconsorcio",), ("bancoconsorcio.cl",)),
    ("coopeuch", ("coopeuch",), ("coopeuch.cl",)),
    ("redbanc", ("redbanc",), ("redbanc.cl",)),
    ("tarjetacencosud", ("tarjetacencosud",), ("tarjetacencosud.cl",)),
    ("transbank", ("transbank", "webpay",), ("transbank.cl", "webpay.cl",)),
    # Retail Chile
    ("solotodo", ("solotodo",), ("solotodo.cl",)),
    ("falabella", ("falabella",), ("falabella.com", "falabella.cl", "bancofalabella.cl",)),
    ("ripley", ("ripley",), ("ripley.cl", "ripley.com.pe", "bancoripley.cl",)),
    ("paris", ("paris",), ("paris.cl",)),
    ("lider", ("lider",), ("lider.cl", "tarjetaliderbci.cl",)),
    ("jumbo", ("jumbo",), ("jumbo.cl",)),
    ("sodimac", ("sodimac",), ("sodimac.cl", "sodimac.com", "falabella.com",)),
    ("pcfactory", ("pcfactory",), ("pcfactory.cl",)),
    # Trámites, educación, logística y telecomunicaciones
    ("chileatiende", ("chileatiende",), ("chileatiende.gob.cl",)),
    ("claveunica", ("claveunica",), ("claveunica.gob.cl",)),
    ("registrocivil", ("registrocivil",), ("registrocivil.cl", "registrocivil.gob.cl",)),
    ("sii", ("sii",), ("sii.cl",)),
    ("inacap", ("inacap",), ("inacap.cl",)),
    ("correoschile", ("correoschile",), ("correos.cl",)),
    ("blueexpress", ("blueexpress",), ("blue.cl",)),
    ("starken", ("starken",), ("starken.cl",)),
    ("entel", ("entel",), ("entel.cl", "entel.pe",)),
    ("movistar", ("movistar",), ("movistar.cl", "movistar.es", "movistar.com",)),
    ("wom", ("wom",), ("wom.cl",)),
    ("claro", ("claro",), ("claro.cl", "clarochile.cl", "claro.com",)),
    ("vtr", ("vtr",), ("vtr.com",)),
)

_LEET = str.maketrans({"0": "o", "1": "l", "3": "e", "5": "s", "7": "t"})
# Coincidencias cortas o palabras comunes: solo exactas. Las coincidencias
# exactas también pueden ser legítimas (p. ej. Paris, Apple, Steam).
_EXACT_ONLY = frozenset({"apple", "steam", "paris", "lider", "jumbo", "claro", "outlook", "entel", "amazon", "google"})
_CONTEXT = ("login", "secure", "verify", "account", "support", "signin", "verificar", "cuenta", "acceso", "ayuda", "soporte", "seguridad", "pago")

@dataclass(frozen=True)
class BrandSignal:
    brand: str
    kind: str

def _one_edit(a: str, b: str) -> bool:
    """Una inserción, eliminación, sustitución o transposición adyacente."""
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        diff = [i for i, (x, y) in enumerate(zip(a, b)) if x != y]
        return len(diff) == 1 or (
            len(diff) == 2 and diff[1] == diff[0] + 1
            and a[diff[0]] == b[diff[1]] and a[diff[1]] == b[diff[0]]
        )
    shorter, longer = (a, b) if len(a) < len(b) else (b, a)
    i = next((i for i, (x, y) in enumerate(zip(shorter, longer)) if x != y), len(shorter))
    return longer[:i] + longer[i + 1:] == shorter

def _official(host: str, domains: tuple[str, ...]) -> bool:
    return any(host == domain or host.endswith("." + domain) for domain in domains)

def detect_brand_signal(host: str) -> BrandSignal | None:
    """Una señal por URL. Se inspeccionan etiquetas y segmentos, no la ruta.
    No se usa distancia de edición para nombres cortos o ambiguos.
    Prioridad: imitación visual/ortográfica > mención exacta; empate por
    alias más específico. Los pesos y umbrales quedan en el analizador.
    """
    host = host.lower().rstrip(".")
    candidates = set()
    # No tomar el TLD final como marca; no concatenar etiquetas distintas.
    for label in host.split(".")[:-1]:
        if not label or label.startswith("xn--"):
            continue
        pieces = [p for p in label.split("-") if p]
        candidates.update(pieces)
        candidates.add("".join(pieces))
    if not candidates:
        return None
    matches = []
    for brand, aliases, domains in BRAND_CATALOG:
        if _official(host, domains):
            continue
        for alias in aliases:
            for candidate in candidates:
                if candidate == alias:
                    matches.append((1, len(alias), brand, "mention"))
                elif len(alias) >= 5 and candidate.translate(_LEET) == alias:
                    matches.append((2, len(alias), brand, "typo"))
                elif len(alias) >= 6 and alias not in _EXACT_ONLY and _one_edit(candidate, alias):
                    matches.append((2, len(alias), brand, "typo"))
                elif len(alias) >= 5 and any(candidate in (alias + term, term + alias) for term in _CONTEXT):
                    matches.append((1, len(alias), brand, "mention"))
    if not matches:
        return None
    _, _, brand, kind = max(matches)
    return BrandSignal(brand, kind)
