PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS cuenta (
    id_usuario INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre_completo TEXT NOT NULL,
    correo_electronico TEXT UNIQUE NOT NULL,
    contrasena TEXT NOT NULL,
    fecha_registro DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS perfil (
    id_perfil INTEGER PRIMARY KEY AUTOINCREMENT,
    id_usuario INTEGER UNIQUE NOT NULL,
    telefono TEXT,
    foto TEXT,
    moneda_principal TEXT NOT NULL DEFAULT 'USD',
    idioma TEXT NOT NULL DEFAULT 'es',
    tema_apariencia TEXT NOT NULL DEFAULT 'light' CHECK (tema_apariencia IN ('light', 'dark', 'system')),
    FOREIGN KEY (id_usuario) REFERENCES cuenta(id_usuario) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS inversion_renta_variable (
    id_inversion_rv INTEGER PRIMARY KEY AUTOINCREMENT,
    id_usuario INTEGER NOT NULL,
    fecha_operacion DATE NOT NULL,
    accion TEXT NOT NULL,
    ticker TEXT NOT NULL,
    broker_entidad TEXT,
    cantidad REAL NOT NULL CHECK (cantidad > 0),
    precio_unitario REAL NOT NULL CHECK (precio_unitario >= 0),
    comision REAL NOT NULL DEFAULT 0 CHECK (comision >= 0),
    costo_total REAL NOT NULL CHECK (costo_total >= 0),
    estado TEXT NOT NULL DEFAULT 'ACTIVA' CHECK (estado IN ('ACTIVA', 'CERRADA', 'CANCELADA')),
    FOREIGN KEY (id_usuario) REFERENCES cuenta(id_usuario) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS inversion_renta_fija (
    id_inversion_rf INTEGER PRIMARY KEY AUTOINCREMENT,
    id_usuario INTEGER NOT NULL,
    fecha_inicio DATE NOT NULL,
    instrumento TEXT NOT NULL,
    entidad TEXT NOT NULL,
    plazo_dias INTEGER NOT NULL CHECK (plazo_dias > 0),
    tasa_interes REAL NOT NULL CHECK (tasa_interes >= 0),
    capital_invertido REAL NOT NULL CHECK (capital_invertido > 0),
    comision REAL NOT NULL DEFAULT 0 CHECK (comision >= 0),
    costo_operacion REAL NOT NULL CHECK (costo_operacion >= 0),
    estado TEXT NOT NULL DEFAULT 'ACTIVA' CHECK (estado IN ('ACTIVA', 'VENCIDA', 'CANCELADA')),
    FOREIGN KEY (id_usuario) REFERENCES cuenta(id_usuario) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS categoria_ingresos (
    id_cat_ing INTEGER PRIMARY KEY AUTOINCREMENT,
    id_usuario INTEGER NOT NULL,
    nombre TEXT NOT NULL,
    color TEXT,
    UNIQUE (id_usuario, nombre),
    FOREIGN KEY (id_usuario) REFERENCES cuenta(id_usuario) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS categoria_gastos (
    id_cat_gas INTEGER PRIMARY KEY AUTOINCREMENT,
    id_usuario INTEGER NOT NULL,
    nombre TEXT NOT NULL,
    color TEXT,
    UNIQUE (id_usuario, nombre),
    FOREIGN KEY (id_usuario) REFERENCES cuenta(id_usuario) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS transacciones_ingresos (
    id_trans_ing INTEGER PRIMARY KEY AUTOINCREMENT,
    id_usuario INTEGER NOT NULL,
    id_cat_ing INTEGER NOT NULL,
    metodo_pago TEXT,
    monto REAL NOT NULL CHECK (monto > 0),
    descripcion TEXT,
    fecha DATE NOT NULL,
    nota TEXT,
    comprobante TEXT,
    FOREIGN KEY (id_usuario) REFERENCES cuenta(id_usuario) ON DELETE CASCADE,
    FOREIGN KEY (id_cat_ing) REFERENCES categoria_ingresos(id_cat_ing) ON DELETE NO ACTION
);

CREATE TABLE IF NOT EXISTS transacciones_gastos (
    id_trans_gas INTEGER PRIMARY KEY AUTOINCREMENT,
    id_usuario INTEGER NOT NULL,
    id_cat_gas INTEGER NOT NULL,
    metodo_pago TEXT,
    monto REAL NOT NULL CHECK (monto > 0),
    descripcion TEXT,
    fecha DATE NOT NULL,
    nota TEXT,
    comprobante TEXT,
    FOREIGN KEY (id_usuario) REFERENCES cuenta(id_usuario) ON DELETE CASCADE,
    FOREIGN KEY (id_cat_gas) REFERENCES categoria_gastos(id_cat_gas) ON DELETE NO ACTION
);

CREATE TABLE IF NOT EXISTS presupuestos (
    id_presupuesto INTEGER PRIMARY KEY AUTOINCREMENT,
    id_usuario INTEGER NOT NULL,
    id_cat_gas INTEGER NOT NULL,
    nombre TEXT NOT NULL,
    monto_limite REAL NOT NULL CHECK (monto_limite > 0),
    periodo TEXT NOT NULL DEFAULT 'MENSUAL' CHECK (periodo IN ('SEMANAL', 'QUINCENAL', 'MENSUAL', 'ANUAL')),
    mes_inicio DATE NOT NULL,
    descripcion TEXT,
    FOREIGN KEY (id_usuario) REFERENCES cuenta(id_usuario) ON DELETE CASCADE,
    FOREIGN KEY (id_cat_gas) REFERENCES categoria_gastos(id_cat_gas) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS consejo_financiero (
    id_consejo INTEGER PRIMARY KEY AUTOINCREMENT,
    id_cat_gas INTEGER,
    titulo TEXT NOT NULL,
    contenido TEXT NOT NULL,
    activo INTEGER NOT NULL DEFAULT 1 CHECK (activo IN (0, 1)),
    FOREIGN KEY (id_cat_gas) REFERENCES categoria_gastos(id_cat_gas) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_inv_rv_usuario ON inversion_renta_variable(id_usuario);
CREATE INDEX IF NOT EXISTS idx_inv_rf_usuario ON inversion_renta_fija(id_usuario);
CREATE INDEX IF NOT EXISTS idx_trans_ing_usuario_fecha ON transacciones_ingresos(id_usuario, fecha);
CREATE INDEX IF NOT EXISTS idx_trans_ing_cat ON transacciones_ingresos(id_cat_ing);
CREATE INDEX IF NOT EXISTS idx_trans_gas_usuario_fecha ON transacciones_gastos(id_usuario, fecha);
CREATE INDEX IF NOT EXISTS idx_trans_gas_cat ON transacciones_gastos(id_cat_gas);
CREATE INDEX IF NOT EXISTS idx_presupuestos_usuario ON presupuestos(id_usuario, id_cat_gas);
