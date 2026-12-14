"""Pruebas de integración del backend Flask alineado con CENTS_FrontEnd y schema.sql."""

import os
import sqlite3
import unittest

from app.core.config import config
from app.database import ESQUEMA_SQL, inicializar_esquema_sqlite, obtener_bd
from app.main import crear_app


class TestBackendEsquemaYContrato(unittest.TestCase):
    def setUp(self):
        self.app = crear_app(sembrar_demo=True)
        self.client = self.app.test_client()

    def test_bd_desconectada_y_esquema_sqlite_valido(self):
        r = self.client.get("/")
        self.assertEqual(r.status_code, 200)
        data = r.get_json()
        self.assertFalse(data["base_de_datos_conectada"])
        self.assertTrue(data["esquema_sqlite_listo"])
        self.assertFalse(os.path.exists(config.ruta_bd))

        with self.assertRaises(RuntimeError):
            with obtener_bd():
                pass

        # Verificar que el DDL exacto de schema.sql es válido en SQLite
        conn = sqlite3.connect(":memory:")
        try:
            inicializar_esquema_sqlite(conn)
            tablas = {
                fila[0]
                for fila in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
            }
            esperadas = {
                "cuenta",
                "perfil",
                "inversion_renta_variable",
                "inversion_renta_fija",
                "categoria_ingresos",
                "categoria_gastos",
                "transacciones_ingresos",
                "transacciones_gastos",
                "presupuestos",
                "consejo_financiero",
            }
            self.assertTrue(esperadas.issubset(tablas))
        finally:
            conn.close()

    def test_requiere_autenticacion_y_flujo_completo_frontend(self):
        # Sin token -> 401
        self.assertEqual(self.client.get("/api/gastos").status_code, 401)
        self.assertEqual(self.client.get("/api/auth/me").status_code, 401)

        # Registro con payload exacto del front ({nombre, correo, clave})
        reg = self.client.post(
            "/api/auth/registro",
            json={"nombre": "Ana Torres", "correo": "ana@test.com", "clave": "Password123"},
        )
        self.assertEqual(reg.status_code, 201)
        body = reg.get_json()
        self.assertIn("token", body)
        self.assertEqual(body["usuario"]["iniciales"], "AT")
        headers = {"Authorization": f"Bearer {body['token']}"}

        # Correo duplicado -> 409
        dup = self.client.post(
            "/api/auth/registro",
            json={"nombre": "Ana Duplicada", "correo": "ana@test.com", "clave": "Password123"},
        )
        self.assertEqual(dup.status_code, 409)

        # Login con clave incorrecta -> 401, con clave correcta -> 200
        self.assertEqual(
            self.client.post("/api/auth/login", json={"correo": "ana@test.com", "clave": "Mal12345"}).status_code,
            401,
        )
        login = self.client.post("/api/auth/login", json={"correo": "ana@test.com", "clave": "Password123"})
        self.assertEqual(login.status_code, 200)
        token = login.get_json()["token"]
        headers = {"Authorization": f"Bearer {token}"}

        # /auth/me y /perfil
        me = self.client.get("/api/auth/me", headers=headers)
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.get_json()["usuario"]["correo"], "ana@test.com")

        upd_perfil = self.client.put(
            "/api/perfil",
            headers=headers,
            json={
                "primer_nombre": "Ana",
                "apellido": "Gomez",
                "correo": "ana@test.com",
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
            self.client.put("/api/auth/clave", headers=headers, json={"actual": "Incorrecta1", "nueva": "NuevaClave123"}).status_code,
            400,
        )
        self.assertEqual(
            self.client.put("/api/auth/clave", headers=headers, json={"actual": "Password123", "nueva": "NuevaClave123"}).status_code,
            200,
        )
        self.assertEqual(
            self.client.post("/api/auth/login", json={"correo": "ana@test.com", "clave": "NuevaClave123"}).status_code,
            200,
        )

        # Recuperación -> 204
        self.assertEqual(
            self.client.post("/api/auth/recuperar", json={"correo": "ana@test.com"}).status_code,
            204,
        )

        # Colecciones CRUD (listas directas JSON como espera SincronizadorAPI)
        cats = self.client.get("/api/categorias", headers=headers).get_json()
        self.assertIn("Alimentación", cats)

        g1 = self.client.post(
            "/api/gastos",
            headers=headers,
            json={"descripcion": "Almuerzo", "monto": 15.5, "categoria": "Alimentación", "metodo": "Tarjeta", "fecha": "14 Dic 2026"},
        )
        self.assertEqual(g1.status_code, 201)
        gid = g1.get_json()["id"]
        gastos = self.client.get("/api/gastos", headers=headers).get_json()
        self.assertEqual(len(gastos), 1)
        self.assertEqual(gastos[0]["descripcion"], "Almuerzo")

        self.assertEqual(
            self.client.put(
                f"/api/gastos/{gid}",
                headers=headers,
                json={"descripcion": "Almuerzo editado", "monto": 20.0, "categoria": "Alimentación", "metodo": "Efectivo", "fecha": "14/12/2026"},
            ).status_code,
            200,
        )

        p1 = self.client.post(
            "/api/presupuestos",
            headers=headers,
            json={"nombre": "Comida", "categoria": "Alimentación", "limite": 100.0},
        )
        self.assertEqual(p1.status_code, 201)
        self.assertEqual(
            self.client.put("/api/presupuestos/limites", headers=headers, json={"limites": {"Alimentación": 200.0}}).status_code,
            200,
        )
        self.assertEqual(self.client.get("/api/presupuestos", headers=headers).get_json()[0]["limite"], 200.0)
        self.assertEqual(self.client.delete("/api/presupuestos/Alimentación", headers=headers).status_code, 200)
        self.assertEqual(self.client.delete(f"/api/gastos/{gid}", headers=headers).status_code, 200)

        # Logout revoca el token
        self.assertEqual(self.client.post("/api/auth/logout", headers=headers).status_code, 200)
        self.assertEqual(self.client.get("/api/gastos", headers=headers).status_code, 401)


if __name__ == "__main__":
    unittest.main()
