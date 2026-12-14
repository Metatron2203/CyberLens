import os
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy import create_engine

from app import administration as admin
from app.database import prepare_database
from app.main import app


class AdministrationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        db = create_engine("sqlite:///" + str(Path(tmp.name) / "test.db"))
        self.addCleanup(db.dispose)
        self.enterContext(patch.object(admin, "engine", db))
        self.enterContext(patch.dict(os.environ, ALLOWED_ORIGINS="https://cyberlens.app"))
        prepare_database(db)
        self.keys = admin.bootstrap()
        self.client = self.browser()

    def browser(self):
        client = TestClient(app, base_url="https://cyberlens.app/api/admin/")
        self.addCleanup(client.close)
        client.headers.update({"origin": "https://cyberlens.app", "x-csrf": "login"})
        return client

    def login(self, name="admin", client=None):
        client = client or self.client
        res = client.post("login", headers={"x-csrf":"login"}, json=dict(name=name, password=self.keys[name]))
        self.assertEqual(res.status_code, 200)
        client.headers["x-csrf"] = client.get("overview").json()["csrf"]
        return res

    def test_bootstrap(self):
        self.assertEqual(len(set(self.keys.values())), 4)
        with self.assertRaises(RuntimeError):
            admin.bootstrap()
        with admin.transaction() as sql:
            for key in sql("SELECT phc FROM admin_accounts").scalars():
                self.assertTrue(key.startswith("$argon2id$"))

    def test_access(self):
        for path in ("overview", "evidence"):
            self.assertEqual(self.client.get(path).status_code, 401)
        self.assertEqual(self.client.post("evaluate", json={"url": "https://example.org"}).status_code, 403)
        self.assertEqual(self.client.post("login", headers={"origin": "https://example.org"},
                         json=dict(name="admin", password=self.keys["admin"])).status_code, 403)

    def test_cookie_csrf_logout(self):
        cookie = self.login().headers["set-cookie"].lower()
        for flag in ("httponly", "secure", "samesite=strict"):
            self.assertIn(flag, cookie)
        self.assertEqual(self.client.post("logout", headers={"x-csrf": "bad"}).status_code, 403)
        self.assertEqual(self.client.post("logout").status_code, 200)
        self.assertEqual(self.client.get("overview").status_code, 401)

    def test_expired(self):
        self.login()
        with admin.transaction() as sql:
            sql("UPDATE admin_sessions SET expires=0")
        self.assertEqual(self.client.get("overview").status_code, 401)

    def test_throttle(self):
        for status in [401]*5 + [429]:
            self.assertEqual(self.client.post("login", json=dict(name="admin", password="invalid")).status_code, status)

    def test_disable_and_guard(self):
        self.login()
        for name in ("prof1", "prof2", "prof3", "admin"):
            other = self.browser()
            self.login(name, other)
            result = self.client.post("accounts", json=dict(name=name, action="desactivar", current=self.keys["admin"]))
            self.assertEqual(result.status_code, 409 if name == "admin" else 200)
            self.assertEqual(other.get("overview").status_code, 200 if name == "admin" else 401)

    def test_password(self):
        self.login()
        body = dict(name="admin", action="cambiar", password="a"*22)
        self.assertEqual(self.client.post("accounts", json=dict(**body, current="x")).status_code, 403)
        self.assertEqual(self.client.post("accounts", json=dict(**body, current=self.keys["admin"])).status_code, 200)
        self.assertEqual(self.client.get("overview").status_code, 401)
        self.keys["admin"] = body["password"]
        self.login()
        res = self.client.post("accounts", json=dict(name="prof1", action="restablecer", current=self.keys["admin"]))
        self.keys["prof1"] = res.json()["temporary"]
        self.login("prof1", self.browser())
        self.assertNotIn(self.keys["prof1"], self.client.get("overview").text)

    def test_private_data(self):
        self.login("prof3")
        with admin.transaction() as sql:
            sql("""INSERT INTO analysis_records(url,risk_score,risk_level,indicators_json,message,created_at)
                   VALUES('https://private.invalid',2,'low','[]','secret',CURRENT_TIMESTAMP)""")
        admin.initialize()
        res = self.client.post("evaluate", json={"url": "https://example.org/?token=secret"})
        self.assertEqual(res.status_code, 200)
        overview = self.client.get("overview")
        self.assertEqual(overview.json()["risks"], {"low": 1})
        self.assertNotIn("private.invalid", overview.text)
        self.assertNotIn("secret", overview.text)
        self.assertEqual(len(self.client.get("evidence").json()["goals"]), 7)

    def test_stale_and_redacted_metrics(self):
        with patch.object(Path, "read_text", return_value='{"at":1,"cpu":4}'):
            self.assertEqual(admin.snapshot(), {})
        with patch.object(Path, "read_text", return_value='{"at":10,"cpu":4,"token":"private"}'), patch.object(admin.time,"time",return_value=11):
            self.assertEqual(admin.snapshot(), {"at":10,"cpu":4})

    def test_roles_migration_legacy_schema(self):
        with tempfile.TemporaryDirectory() as folder:
            db = create_engine("sqlite:///" + str(Path(folder) / "legacy.db"))
            try:
                with patch.object(admin, "engine", db):
                    with admin.transaction() as sql:
                        sql("CREATE TABLE admin_accounts(name TEXT PRIMARY KEY, phc TEXT NOT NULL, active INTEGER NOT NULL)")
                        sql("INSERT INTO admin_accounts VALUES('admin','hash1',1),('prof1','hash2',0)")
                    admin.initialize()
                    admin.initialize()
                    with admin.transaction(False) as sql:
                        rows = sql("SELECT name,phc,active,role FROM admin_accounts ORDER BY name").all()
                        self.assertEqual(rows, [("admin","hash1",1,"OWNER"), ("prof1","hash2",0,"EVALUATOR")])
            finally:
                db.dispose()

    def test_roles_evaluator_access(self):
        for name in admin.NAMES[1:]:
            client = self.browser()
            self.login(name, client)
            summary = client.get("overview").json()
            self.assertEqual(summary["role"], "EVALUATOR")
            self.assertEqual([a["name"] for a in summary["accounts"]], [name])
            self.assertIn("host", summary)
            self.assertIn("events", summary)
            self.assertIn("brands", client.get("evidence").json())
            self.assertEqual(client.post("evaluate", json={"url":"https://example.org"}).status_code, 200)

    def test_roles_forbid_privilege_escalation(self):
        self.login("prof1")
        owner, other = self.browser(), self.browser()
        self.login("admin", owner)
        self.login("prof2", other)
        with admin.transaction(False) as sql:
            before = sql("SELECT * FROM admin_accounts ORDER BY name").all()
        for target in ("admin", "prof1", "prof2", "prof3", "new"):
            for action in ("crear", "activar", "desactivar", "restablecer", "revocar", "rol", "cambiar"):
                if target == "prof1" and action == "cambiar":
                    continue
                with self.subTest(target=target, action=action):
                    body = dict(name=target, action=action, current=self.keys["prof1"], password="q"*22)
                    self.assertEqual(self.client.post("accounts", json=body).status_code, 403)
        for key in ("role", "permissions", "actor", "active"):
            body = dict(name="prof1", action="cambiar", current=self.keys["prof1"], password="q"*22)
            body[key] = "OWNER"
            self.assertEqual(self.client.post("accounts", json=body).status_code, 403)
        for browser in (owner, other, self.client):
            self.assertEqual(browser.get("overview").status_code, 200)
        with admin.transaction(False) as sql:
            self.assertEqual(before, sql("SELECT * FROM admin_accounts ORDER BY name").all())

    def test_roles_change_own_password(self):
        self.login("prof2")
        other = self.browser()
        self.login("admin", other)
        body = dict(name="prof2", action="cambiar", current=self.keys["prof2"], password="z"*22)
        self.assertEqual(self.client.post("accounts", json=body).status_code, 200)
        self.assertEqual(self.client.get("overview").status_code, 401)
        self.assertEqual(other.get("overview").status_code, 200)
        self.keys["prof2"] = body["password"]
        self.login("prof2")
        self.assertEqual(self.client.get("overview").json()["role"], "EVALUATOR")

    def test_roles_owner_control(self):
        self.login()
        summary = self.client.get("overview").json()
        self.assertEqual(summary["role"], "OWNER")
        self.assertEqual([a["role"] for a in summary["accounts"]], ["OWNER"] + ["EVALUATOR"]*3)
        for action in ("desactivar", "activar", "restablecer"):
            body = dict(name="prof3", action=action, current=self.keys["admin"])
            res = self.client.post("accounts", json=body)
            self.assertEqual(res.status_code, 200)
        self.keys["prof3"] = res.json()["temporary"]
        self.login("prof3", self.browser())

    def test_direct_password_all_teachers(self):
        self.login()
        for name in admin.NAMES[1:]:
            old = self.browser()
            self.login(name, old)
            key = admin.secrets.token_hex(4)
            body = dict(name=name, action="establecer", current=self.keys["admin"],
                        password=key, confirmation=key)
            res = self.client.post("accounts", json=body)
            self.assertEqual(res.status_code, 200)
            self.assertNotIn("temporary", res.json())
            self.assertEqual(old.get("overview").status_code, 401)
            self.keys[name] = key
            self.login(name, self.browser())
            self.assertFalse(key in self.client.get("overview").text)

    def test_direct_password_validation(self):
        self.login()
        body = dict(name="prof1", action="establecer", current=self.keys["admin"])
        for password, confirmation in [("a"*7,"a"*7), ("a"*129,"a"*129), ("a"*8,"b"*8), ("a"*8,None)]:
            response = self.client.post("accounts", json=dict(body,password=password,confirmation=confirmation))
            self.assertEqual(response.status_code, 422)
        self.assertEqual(self.client.post("accounts",json=dict(body,current="invalid",
                         password="b"*8,confirmation="b"*8)).status_code,403)
        self.login("prof1", self.browser())

    def test_direct_password_forbidden(self):
        for name in admin.NAMES[1:]:
            client = self.browser()
            self.login(name, client)
            for target in admin.NAMES:
                res = client.post("accounts",json=dict(name=target, action="establecer",
                    current=self.keys[name],password="a"*16,confirmation="a"*16))
                self.assertEqual(res.status_code,403)
        self.login()

    def test_own_password_boundaries(self):
        for name, minimum in [("admin",16),("prof1",8)]:
            client = self.browser()
            self.login(name,client)
            for size, status in [(minimum-1,422),(minimum,200)]:
                res = client.post("accounts",json=dict(name=name,action="cambiar",
                    current=self.keys[name],password="x"*size,confirmation="x"*size))
                self.assertEqual(res.status_code,status)

    def test_password_while_disabled_or_limited(self):
        self.login()
        body = dict(name="prof1",current=self.keys["admin"])
        self.client.post("accounts",json=dict(body,action="desactivar"))
        res = self.client.post("accounts",json=dict(body,action="restablecer"))
        self.assertFalse(res.json()["active"])
        browser = self.browser()
        credentials = dict(name="prof1",password=res.json()["temporary"])
        self.assertEqual(browser.post("login",json=credentials).status_code,401)
        self.client.post("accounts",json=dict(body,action="activar"))
        for _ in range(4):
            self.assertEqual(browser.post("login",json=dict(credentials,password="incorrect")).status_code,401)
        res = self.client.post("accounts",json=dict(body,action="restablecer"))
        self.assertTrue(res.json()["limited"])
        self.assertEqual(browser.post("login",json=dict(credentials,password=res.json()["temporary"])).status_code,429)
