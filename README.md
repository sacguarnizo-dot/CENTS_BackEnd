# CENTS - Backend API (Flask + SQLite)

Backend REST en **Python + Flask** con base de datos local **SQLite** (`cents.db`), diseñado a partir de las pantallas, formularios y reglas de negocio de `CENTS_FrontEnd`.

> **Servidor local autónomo**: No requiere servidor de base de datos externo ni servidor ASGI aparte. Al iniciar se crea automáticamente `cents.db` con todas las tablas y la cuenta demo, y guarda de forma persistente credenciales, perfiles, gastos, ingresos, presupuestos, inversiones y configuraciones.

---

## 📁 Estructura del Proyecto

```text
CENTS_BackEnd/
├── run.py                       # Punto de entrada directo del servidor local
├── README.md
├── requirements.txt
├── .gitignore
├── app/
│   ├── __init__.py
│   ├── main.py                  # Aplicación Flask, registro de blueprints y manejadores
│   ├── database.py              # Conexión SQLite, esquema de tablas y datos iniciales
│   ├── core/
│   │   ├── config.py            # Configuración general y ruta de SQLite
│   │   ├── errores.py           # Validaciones y ErrorAPI JSON
│   │   ├── seguridad.py         # Hash PBKDF2-SHA256 y tokens HMAC-SHA256
│   │   ├── dependencias.py      # Resolución del usuario autenticado en SQLite
│   │   └── utilidades.py        # Fechas, números, paginación, CSV y PDF
│   ├── models/
│   │   └── entidades.py         # Entidades y catálogos base
│   ├── repositories/
│   │   └── sqlite_repo.py       # Consultas y persistencia SQLite
│   ├── services/                # Lógica de negocio por módulo
│   │   ├── auth_service.py
│   │   ├── usuario_service.py
│   │   ├── configuracion_service.py
│   │   ├── dashboard_service.py
│   │   ├── gasto_service.py
│   │   ├── ingreso_service.py
│   │   ├── presupuesto_service.py
│   │   └── inversion_service.py
│   └── routers/                 # Blueprints Flask agrupados por recurso
│       ├── auth.py
│       ├── usuario.py
│       ├── configuracion.py
│       ├── dashboard.py
│       ├── gastos.py
│       ├── ingresos.py
│       ├── presupuestos.py
│       ├── categorias.py
│       ├── inversiones.py
│       └── consejos.py
└── tests/
    ├── test_utilidades.py
    └── test_api.py
```

---

## 🚀 Cómo Ejecutar el Servidor Local

1. Asegúrate de tener `Flask` instalado (ya viene incluido si usas el entorno global):
   ```bash
   pip install -r requirements.txt
   ```
2. Inicia el servidor local:
   ```bash
   python run.py
   ```
   El servidor quedará escuchando en `http://127.0.0.1:8000` y creará `cents.db` automáticamente.

---

## 🔗 Módulos y Endpoints Principales (`/api`)

- **Autenticación (`/api/auth`)**: `POST /login`, `POST /registro`, `POST /recuperar-contrasena`, `POST /cambiar-contrasena`, `POST /logout`
  - Usuario demo inicial en SQLite: `usuario@gmail.com` / `Cents2026`
  - Cualquier cuenta creada con `/api/auth/registro` queda guardada en `cents.db` para volver a iniciar sesión con ese correo y contraseña.
- **Usuario (`/api/usuario`)**: `GET /perfil`, `PUT /perfil`, `POST /foto`
- **Configuración (`/api/configuracion`)**: `GET /`, `PUT /preferencias`, `PUT /notificaciones`, `PUT /seguridad`, `GET /privacidad`
- **Dashboard (`/api/dashboard`)**: `GET /`
- **Gastos (`/api/gastos`)**: `GET /`, `GET /exportar?formato=csv|pdf`, `GET /{id}`, `POST /`, `PUT /{id}`, `DELETE /{id}`
- **Ingresos (`/api/ingresos`)**: `GET /resumen`, `GET /`, `GET /exportar?formato=csv|pdf`, `GET /{id}`, `POST /`, `PUT /{id}`, `DELETE /{id}`
- **Presupuestos (`/api/presupuestos`)**: `GET /`, `GET /alertas`, `POST /`, `PUT /{id}`, `DELETE /{id}`
- **Categorías (`/api/categorias`)**: `GET /`, `POST /`, `DELETE /{nombre}`
- **Inversiones (`/api/inversiones`)**: `GET /`, `GET /exportar?formato=csv|pdf`, `POST/PUT/DELETE /renta-fija`, `POST/PUT/DELETE /renta-variable`
- **Consejos (`/api/consejos`)**: `GET /?aleatorio=false|true`

---

## 🧪 Pruebas

```bash
python -m unittest discover -s tests -v
```
