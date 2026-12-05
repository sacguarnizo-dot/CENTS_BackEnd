"""Pruebas de integración de los endpoints FastAPI de CENTS."""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.repositories.memoria import repositorio


@pytest.fixture(autouse=True)
def reset_repositorio():
    repositorio.reiniciar()
    yield
    repositorio.reiniciar()


client = TestClient(app)


def test_raiz_y_dashboard():
    r = client.get("/")
    assert r.status_code == 200
    assert r.json()["estado"] == "Servidor funcionando correctamente"

    dash = client.get("/api/dashboard")
    assert dash.status_code == 200
    data = dash.json()
    assert data["total_gastado"] == 1245.80
    assert len(data["ultimos_movimientos"]) == 5


def test_flujo_auth_registro_login_y_perfil():
    reg = client.post(
        "/api/auth/registro",
        json={
            "nombre_completo": "Ana Torres",
            "correo": "ana@gmail.com",
            "contrasena": "Password123",
            "confirmar_contrasena": "Password123",
            "acepta_terminos": True,
        },
    )
    assert reg.status_code == 201
    token = reg.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    perfil = client.get("/api/usuario/perfil", headers=headers)
    assert perfil.status_code == 200
    assert perfil.json()["iniciales"] == "AT"

    editado = client.put(
        "/api/usuario/perfil",
        headers=headers,
        json={"primer_nombre": "Ana", "apellido": "Pérez", "telefono": "+593 98 111 2222"},
    )
    assert editado.status_code == 200
    assert editado.json()["iniciales"] == "AP"


def test_gastos_presupuestos_y_exportar():
    crear = client.post(
        "/api/gastos",
        json={
            "descripcion": "Almuerzo",
            "monto": 20.0,
            "categoria": "Alimentación",
            "metodo": "Efectivo",
            "fecha": "01/11/2026",
        },
    )
    assert crear.status_code == 201
    gasto_id = crear.json()["id"]
    assert crear.json()["fecha"] == "01 Nov 2026"

    presup = client.get("/api/presupuestos", params={"categoria": "Alimentación"}).json()
    assert presup["presupuestos"][0]["gastado"] == 200.00

    csv_resp = client.get("/api/gastos/exportar")
    assert csv_resp.status_code == 200
    assert "Supermercado semanal" in csv_resp.text

    pdf_resp = client.get("/api/gastos/exportar", params={"formato": "pdf"})
    assert pdf_resp.status_code == 200
    assert pdf_resp.headers["content-type"] == "application/pdf"
    assert pdf_resp.content.startswith(b"%PDF-1.4")

    del_resp = client.delete(f"/api/gastos/{gasto_id}")
    assert del_resp.status_code == 204


def test_alerta_presupuesto_y_consejos():
    crear = client.post(
        "/api/gastos",
        json={
            "descripcion": "Compra grande supermercado",
            "monto": 100.0,
            "categoria": "Alimentación",
            "metodo": "Tarjeta",
            "fecha": "01/11/2026",
        },
    )
    assert crear.status_code == 201
    alerta = crear.json()["alerta_presupuesto"]
    assert alerta is not None
    assert alerta["nivel"] == "peligro"
    assert "consejo" in alerta

    alertas = client.get("/api/presupuestos/alertas")
    assert alertas.status_code == 200
    assert len(alertas.json()) >= 1

    consejos = client.get("/api/consejos", params={"aleatorio": True})
    assert consejos.status_code == 200
    assert len(consejos.json()["recomendaciones"]) == 3


def test_ingresos_inversiones_y_configuracion():
    ing = client.post(
        "/api/ingresos",
        json={"descripcion": "Bono extra", "monto": 150.0, "categoria": "Bonos", "metodo": "Depósito"},
    )
    assert ing.status_code == 201

    inv = client.get("/api/inversiones", params={"entidad": "PRODUBANCO"})
    assert inv.status_code == 200
    assert inv.json()["renta_fija"]["total"] == 3

    pref = client.put(
        "/api/configuracion/preferencias",
        json={"moneda": "EUR (€)", "tema": "oscuro"},
    )
    assert pref.status_code == 200
    assert pref.json()["moneda"] == "EUR (€)"
    assert pref.json()["tema"] == "oscuro"
