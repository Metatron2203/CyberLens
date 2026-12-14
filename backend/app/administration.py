"""Administrative API. SQLite transactions serialize revocations and account changes."""
import getpass
import hashlib
import warnings
import json
import os
import secrets
import sys
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Literal

from cryptography.exceptions import InvalidKey
from cryptography.hazmat.primitives.kdf.argon2 import Argon2id
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field, ValidationError

from app.analyzer.brand_catalog import BRAND_CATALOG, CATALOG_VERSION
from app.analyzer.url_analyzer import analyze_url
from app.database import engine
from app.schemas.analysis import AnalyzeRequest

NAMES = ("admin", "prof1", "prof2", "prof3")
COOKIE = "__Host-cyberlens_admin"
TTL = 3600
router = APIRouter(prefix="/api/admin", include_in_schema=False)
EVIDENCE = json.loads(Path(__file__).with_name("evidence.json").read_text("utf8"))


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def encode(password):
    return Argon2id(salt=secrets.token_bytes(16), length=32, iterations=3,
                    lanes=1, memory_cost=65536).derive_phc_encoded(password.encode())


def matches(password, encoded):
    try:
        Argon2id.verify_phc_encoded(password.encode(), encoded)
        return True
    except InvalidKey:
        return False


@contextmanager
def transaction(write=True):
    with engine.begin() as conn:
        sql = conn.exec_driver_sql
        sql("BEGIN IMMEDIATE" if write else "BEGIN")
        yield sql


def initialize():
    with transaction() as sql:
        sql("CREATE TABLE IF NOT EXISTS admin_accounts(name TEXT PRIMARY KEY, phc TEXT NOT NULL, active INTEGER NOT NULL)")
        # SQLite 3.31+. A computed role cannot be overwritten by a request.
        columns = {row.name for row in sql("PRAGMA table_xinfo(admin_accounts)")}
        if "role" not in columns:
            sql("""ALTER TABLE admin_accounts ADD COLUMN role TEXT GENERATED ALWAYS AS
                   (CASE name WHEN 'admin' THEN 'OWNER' ELSE 'EVALUATOR' END) VIRTUAL""")
        sql("CREATE TABLE IF NOT EXISTS admin_sessions(id TEXT PRIMARY KEY, name TEXT REFERENCES admin_accounts(name), expires INTEGER)")
        sql("CREATE TABLE IF NOT EXISTS admin_events(at INTEGER, actor TEXT, action TEXT, target TEXT)")
        sql("CREATE INDEX IF NOT EXISTS admin_recent ON admin_events(at)")


def bootstrap(owner_password=None):
    initialize()
    with transaction() as sql:
        if sql("SELECT 1 FROM admin_accounts").first():
            raise RuntimeError("Ya existen cuentas")
        passwords = {name: secrets.token_urlsafe(24) for name in NAMES}
        if owner_password is not None:
            if not 16 <= len(owner_password) <= 128:
                raise ValueError("Longitud inválida")
            passwords["admin"] = owner_password
        for name, password in passwords.items():
            sql("INSERT INTO admin_accounts(name,phc,active) VALUES(?,?,1)", (name, encode(password)))
            event(sql, "local", "alta", name)
    return passwords


def event(sql, actor, action, target=""):
    sql("INSERT INTO admin_events VALUES(?,?,?,?)", (int(time.time()), actor, action, target))


def origin(req):
    allowed = os.getenv("ALLOWED_ORIGINS", "https://cyberlens.app").split(",")
    value = req.headers.get("origin", "")
    if value not in allowed or not value.startswith("https://"):
        raise HTTPException(403)


def authorized(req: Request):
    write = req.method != "GET"
    token = req.cookies.get(COOKIE, "")
    if write:
        origin(req)
        if not secrets.compare_digest(req.headers.get("x-csrf", "").encode(), digest("csrf:" + token).encode()):
            raise HTTPException(403)
    with transaction(write) as sql:
        name = sql("""SELECT name FROM admin_sessions JOIN admin_accounts USING(name)
                      WHERE id=? AND expires>? AND active=1""", (digest(token), int(time.time()))).scalar()
        if not name:
            raise HTTPException(401)
        yield sql, name


class Credentials(BaseModel):
    name: str = Field(max_length=32)
    password: str = Field(min_length=1, max_length=128)


@router.post("/login")
def login(data: Credentials, req: Request, response: Response):
    origin(req)
    if req.headers.get("x-csrf") != "login":
        raise HTTPException(403)
    now = int(time.time())
    actor = data.name if data.name in NAMES else "desconocido"
    with transaction() as sql:
        failures = sql("""SELECT actor FROM admin_events WHERE at>? AND action='rechazo'
                          ORDER BY at DESC LIMIT 20""", (now-300,)).scalars().all()
        if failures.count(actor) >= 5 or len(failures) >= 20:
            raise HTTPException(429)
        row = sql("SELECT phc,active FROM admin_accounts WHERE name=?", (actor,)).first()
        if not row:
            encode(data.password)
        if row and matches(data.password, row.phc) and row.active:
            token = secrets.token_urlsafe(32)
            sql("DELETE FROM admin_sessions WHERE expires<=? OR id=?", (now, digest(req.cookies.get(COOKIE, ""))))
            sql("INSERT INTO admin_sessions VALUES(?,?,?)", (digest(token), actor, now+TTL))
            event(sql, actor, "entrada")
            response.set_cookie(COOKIE, token, secure=True, httponly=True, samesite="strict", max_age=TTL, path="/")
            return {"name": actor}
        event(sql, actor, "rechazo", "cuenta inactiva" if row and not row.active else "credenciales inválidas")
    raise HTTPException(401)


@router.post("/logout")
def logout(req: Request, response: Response, auth=Depends(authorized)):
    sql, actor = auth
    sql("DELETE FROM admin_sessions WHERE id=?", (digest(req.cookies[COOKIE]),))
    event(sql, actor, "salida")
    response.delete_cookie(COOKIE, secure=True, httponly=True, samesite="strict")
    return {"ok": True}


class Update(BaseModel):
    name: Literal["admin", "prof1", "prof2", "prof3"]
    action: Literal["establecer", "activar", "desactivar", "restablecer", "cambiar"]
    current: str = Field(min_length=1, max_length=128)
    password: str | None = Field(default=None, max_length=128)
    confirmation: str | None = Field(default=None, max_length=128)


@router.post("/accounts")
def accounts(payload: dict, auth=Depends(authorized)):
    sql, actor = auth
    role = sql("SELECT role FROM admin_accounts WHERE name=?", (actor,)).scalar()
    target, operation = payload.get("name"), payload.get("action")
    own_change = target == actor and operation == "cambiar"
    management = (actor == "admin" and role == "OWNER" and target in NAMES
                  and (operation in ("activar", "desactivar", "restablecer")
                       or (operation == "establecer" and target != actor)))
    if not (own_change or management) or payload.keys() - Update.model_fields.keys():
        event(sql, actor, "operación denegada")
        return Response(status_code=403)
    try:
        data = Update.model_validate(payload)
    except ValidationError:
        raise HTTPException(422, "Datos de cuenta inválidos") from None
    if sql("SELECT count(*) FROM admin_events WHERE actor=? AND action='clave inválida' AND at>?",
           (actor, int(time.time())-300)).scalar() >= 5:
        raise HTTPException(429)
    if not matches(data.current, sql("SELECT phc FROM admin_accounts WHERE name=?", (actor,)).scalar()):
        event(sql, actor, "clave inválida")
        return Response(status_code=403)
    name, action = data.name, data.action
    result = {"ok": True}
    if action not in ("establecer", "cambiar") and (data.password is not None or data.confirmation is not None):
        raise HTTPException(422, "La operación seleccionada no admite una contraseña nueva.")
    if action in ("establecer", "cambiar"):
        minimum = 16 if name == "admin" else 8
        if not data.password or len(data.password) < minimum:
            raise HTTPException(422, f"La contraseña requiere al menos {minimum} caracteres.")
        if (action == "establecer" or data.confirmation is not None) and data.password != data.confirmation:
            raise HTTPException(422, "Las contraseñas no coinciden.")
        if data.password == data.current:
            raise HTTPException(400, "Elige una contraseña distinta de la que usas para autorizar.")
        if not data.password.strip():
            raise HTTPException(422, "La contraseña no puede contener solo espacios.")
    if action in ("activar", "desactivar"):
        if action == "desactivar" and (name == actor or not sql(
                "SELECT 1 FROM admin_accounts WHERE active=1 AND name<>?", (name,)).first()):
            raise HTTPException(409)
        sql("UPDATE admin_accounts SET active=? WHERE name=?", (int(action == "activar"), name))
    else:
        if action == "restablecer":
            if actor == name:
                raise HTTPException(409)
            result["temporary"] = secrets.token_urlsafe(24)
        sql("UPDATE admin_accounts SET phc=? WHERE name=?", (encode(result.get("temporary", data.password)), name))
    sql("DELETE FROM admin_sessions WHERE name=?", (name,))
    event(sql, actor, action, name)
    result["active"] = bool(sql("SELECT active FROM admin_accounts WHERE name=?", (name,)).scalar())
    failures = sql("SELECT actor FROM admin_events WHERE at>? AND action='rechazo' LIMIT 20",
                   (int(time.time()) - 300,)).scalars().all()
    result["limited"] = len(failures) >= 20 or failures.count(name) >= 5
    return result


def snapshot():
    try:
        data = json.loads(Path("/run/cyberlens/status.json").read_text())
        if 0 <= time.time()-data["at"] < 90:
            return {k: v for k, v in data.items() if k in
                    ("cpu", "ram", "disk", "uptime", "tls", "at", "frontend", "backend", "nginx", "dns")
                    and type(v) in (int, float, bool)}
    except (OSError, TypeError, ValueError, KeyError):
        pass
    return {}


@router.get("/overview")
def overview(req: Request, auth=Depends(authorized)):
    sql, actor = auth
    levels = dict(sql("""SELECT CASE WHEN risk_level IN ('low','medium','high') THEN risk_level ELSE 'other' END,
                         count(*) FROM analysis_records GROUP BY 1""").all())
    role = sql("SELECT role FROM admin_accounts WHERE name=?", (actor,)).scalar()
    visible = sql("""SELECT name,active,role FROM admin_accounts
                     WHERE name=? OR ?='OWNER' ORDER BY name""", (actor, role))
    return dict(name=actor, role=role, csrf=digest("csrf:" + req.cookies[COOKIE]), version=req.app.version,
                at=int(time.time()), risks=levels, host=snapshot(),
                accounts=[dict(r) for r in visible.mappings()],
                events=[dict(r) for r in sql("SELECT * FROM admin_events ORDER BY rowid DESC LIMIT 50").mappings()])


@router.get("/evidence")
def evidence(auth=Depends(authorized)):
    return dict(**EVIDENCE, brands=BRAND_CATALOG, catalog=CATALOG_VERSION)


@router.post("/evaluate")
def evaluate(data: AnalyzeRequest, auth=Depends(authorized)):
    try:
        result = analyze_url(str(data.url))
    except ValueError:
        raise HTTPException(400) from None
    event(*auth, "evaluación")
    return {k: result[k] for k in ("risk_level", "risk_score", "indicators")}


if __name__ == "__main__":
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        sys.exit("Se requiere terminal privada interactiva")
    initialize()
    with transaction(False) as sql:
        if sql("SELECT 1 FROM admin_accounts").first():
            sys.exit("Ya existen cuentas. Usa el panel para gestionar las contraseñas.")
    warnings.simplefilter("error", getpass.GetPassWarning)
    owner = getpass.getpass("Nueva contraseña de admin (16 a 128 caracteres): ")
    if not 16 <= len(owner) <= 128 or not owner.strip() or owner != getpass.getpass("Confirmar contraseña: "):
        sys.exit("Longitud o confirmación inválida.")
    bootstrap(owner)
    print("Alta completada. Asigna las claves de los profesores desde Cuentas.")
