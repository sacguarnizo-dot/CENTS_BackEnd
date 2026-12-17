"""Pruebas de integración del backend Flask conectado a PostgreSQL (`Cents_DB`)."""

import unittest

from app import repositories
from app.main import crear_app


class TestBackendPostgreSQL(unittest.TestCase):
    CORREO_TEST = "ana_pg_test@cents.local"

    def setUp(self):
        self.app = crear_app(sembrar_demo=True, usar_bd=True)
        repositories.repo.eliminar_cuenta_por_correo(self.CORREO_TEST)
        self.client = self.app.test_client()

    def tearDown(self):
        if repositories.repo is not None and hasattr(repositories.repo, "eliminar_cuenta_por_correo"):
            repositories.repo.eliminar_cuenta_por_correo(self.CORREO_TEST)

    def test_raiz_y_consejos_postgresql(self):
        r = self.client.get("/")
        self.assertEqual(r.status_code, 200)
        data = r.get_json()
        self.assertEqual(data["framework"], "Flask")
        self.assertEqual(data["base_de_datos"], "PostgreSQL (Cents_DB)")

        c = self.client.get("/api/consejos")
        self.assertEqual(c.status_code, 200)
        self.assertGreaterEqual(len(c.get_json()), 1)

    def test_flujo_completo_persistencia_postgresql(self):
        # Sin token -> 401
        self.assertEqual(self.client.get("/api/gastos").status_code, 401)
        self.assertEqual(self.client.get("/api/auth/me").status_code, 401)

        # Registro persistente en Cents_DB
        reg = self.client.post(
            "/api/auth/registro",
            json={"nombre": "Ana Torres", "correo": self.CORREO_TEST, "clave": "Password123"},
        )
        self.assertEqual(reg.status_code, 201)
        body = reg.get_json()
        self.assertIn("token", body)
        self.assertEqual(body["usuario"]["iniciales"], "AT")

        # Correo duplicado -> 409
        dup = self.client.post(
            "/api/auth/registro",
            json={"nombre": "Ana Duplicada", "correo": self.CORREO_TEST, "clave": "Password123"},
        )
        self.assertEqual(dup.status_code, 409)

        # Reiniciar app y comprobar que el login sigue funcionando desde PostgreSQL
        app_reiniciada = crear_app(sembrar_demo=True, usar_bd=True)
        cliente_nuevo = app_reiniciada.test_client()

        self.assertEqual(
            cliente_nuevo.post("/api/auth/login", json={"correo": self.CORREO_TEST, "clave": "Mal12345"}).status_code,
            401,
        )
        login = cliente_nuevo.post("/api/auth/login", json={"correo": self.CORREO_TEST, "clave": "Password123"})
        self.assertEqual(login.status_code, 200)
        headers = {"Authorization": f"Bearer {login.get_json()['token']}"}

        # Perfil y preferencias
        upd_perfil = cliente_nuevo.put(
            "/api/perfil",
            headers=headers,
            json={
                "primer_nombre": "Ana",
                "apellido": "Gomez",
                "correo": self.CORREO_TEST,
                "telefono": "+593 98 111 2222",
                "moneda": "EUR (€)",
                "idioma": "English (EN)",
                "tema": "oscuro",
            },
        )
        self.assertEqual(upd_perfil.status_code, 200)
        self.assertEqual(upd_perfil.get_json()["usuario"]["iniciales"], "AG")
        self.assertEqual(upd_perfil.get_json()["usuario"]["moneda"], "EUR (€)")
        self.assertEqual(upd_perfil.get_json()["usuario"]["tema"], "oscuro")

        # Cambio de contraseña
        self.assertEqual(
            cliente_nuevo.put("/api/auth/clave", headers=headers, json={"actual": "Password123", "nueva": "NuevaClave123"}).status_code,
            200,
        )
        self.assertEqual(
            cliente_nuevo.post("/api/auth/login", json={"correo": self.CORREO_TEST, "clave": "NuevaClave123"}).status_code,
            200,
        )

        # CRUD Gastos, Ingresos, Presupuestos y Categorías en PostgreSQL
        cat_ok = cliente_nuevo.post("/api/categorias", headers=headers, json={"nombre": "Mascotas"})
        self.assertEqual(cat_ok.status_code, 201)

        g1 = cliente_nuevo.post(
            "/api/gastos",
            headers=headers,
            json={"descripcion": "Veterinario", "monto": 35.0, "categoria": "Mascotas", "metodo": "Tarjeta", "fecha": "16 Dic 2026"},
        )
        self.assertEqual(g1.status_code, 201)
        gid = g1.get_json()["id"]

        i1 = cliente_nuevo.post(
            "/api/ingresos",
            headers=headers,
            json={"descripcion": "Sueldo", "monto": 950.0, "categoria": "Salario", "metodo": "Transferencia", "fecha": "16 Dic 2026"},
        )
        self.assertEqual(i1.status_code, 201)

        p1 = cliente_nuevo.post(
            "/api/presupuestos",
            headers=headers,
            json={"nombre": "Mascotas", "categoria": "Mascotas", "limite": 100.0},
        )
        self.assertEqual(p1.status_code, 201)
        self.assertEqual(
            cliente_nuevo.put("/api/presupuestos/limites", headers=headers, json={"limites": {"Mascotas": 200.0}}).status_code,
            200,
        )
        self.assertEqual(cliente_nuevo.get("/api/presupuestos", headers=headers).get_json()[0]["limite"], 200.0)

        # Eliminar categoría con gastos existentes conserva el gasto reasignándolo a 'Otros'
        self.assertEqual(cliente_nuevo.delete("/api/categorias/Mascotas", headers=headers).status_code, 200)
        gastos = cliente_nuevo.get("/api/gastos", headers=headers).get_json()
        self.assertEqual(len(gastos), 1)
        self.assertEqual(gastos[0]["id"], gid)
        self.assertEqual(gastos[0]["categoria"], "Otros")

        # Logout
        self.assertEqual(cliente_nuevo.post("/api/auth/logout", headers=headers).status_code, 200)
        self.assertEqual(cliente_nuevo.get("/api/gastos", headers=headers).status_code, 401)


if __name__ == "__main__":
    unittest.main()
