-- Esquema de Base de Datos de Cents - Prototipo (SQL / PostgreSQL)

CREATE TABLE Cuenta (
    id_usuario SERIAL PRIMARY KEY,
    nombre_completo VARCHAR(50) NOT NULL,
    correo_electronico VARCHAR(50) UNIQUE NOT NULL,
    contrasena VARCHAR(255) NOT NULL,
    fecha_registro TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE Perfil (
    id_perfil SERIAL PRIMARY KEY,
    id_usuario INTEGER UNIQUE NOT NULL,
    telefono VARCHAR(20),
    foto TEXT,
    moneda_principal VARCHAR(5) NOT NULL DEFAULT 'USD',
    idioma VARCHAR(5) NOT NULL DEFAULT 'es',
    tema_apariencia VARCHAR(15) NOT NULL DEFAULT 'light',
    CONSTRAINT fk_perfil_usuario
        FOREIGN KEY (id_usuario) REFERENCES Cuenta(id_usuario)
        ON DELETE CASCADE
);

CREATE TABLE Inversion_renta_variable (
    id_inversion_rv SERIAL PRIMARY KEY,
    id_usuario INTEGER NOT NULL,
    fecha_operacion DATE NOT NULL,
    accion VARCHAR(80) NOT NULL,
    ticker VARCHAR(10) NOT NULL,
    broker_entidad VARCHAR(80),
    cantidad DECIMAL(12, 4) NOT NULL,
    precio_unitario DECIMAL(12, 2) NOT NULL,
    comision DECIMAL(10, 2) NOT NULL DEFAULT 0,
    costo_total DECIMAL(12, 2) NOT NULL,
    estado VARCHAR(20) NOT NULL DEFAULT 'ACTIVA',
    CONSTRAINT fk_inv_rv_usuario
        FOREIGN KEY (id_usuario) REFERENCES Cuenta(id_usuario)
        ON DELETE CASCADE
);

CREATE TABLE Inversion_renta_fija (
    id_inversion_rf SERIAL PRIMARY KEY,
    id_usuario INTEGER NOT NULL,
    fecha_inicio DATE NOT NULL,
    instrumento VARCHAR(80) NOT NULL,
    entidad VARCHAR(80) NOT NULL,
    plazo_dias INT NOT NULL,
    tasa_interes DECIMAL(5, 2) NOT NULL,
    capital_invertido DECIMAL(12, 2) NOT NULL,
    comision DECIMAL(10, 2) NOT NULL DEFAULT 0,
    costo_operacion DECIMAL(12, 2) NOT NULL,
    estado VARCHAR(20) NOT NULL DEFAULT 'ACTIVA',
    CONSTRAINT fk_inv_rf_usuario
        FOREIGN KEY (id_usuario) REFERENCES Cuenta(id_usuario)
        ON DELETE CASCADE
);

CREATE TABLE Categoria_ingresos (
    id_cat_ing SERIAL PRIMARY KEY,
    id_usuario INTEGER NOT NULL,
    nombre VARCHAR(30) NOT NULL,
    color VARCHAR(30),
    CONSTRAINT uq_cat_ing_usuario_nombre UNIQUE (id_usuario, nombre),
    CONSTRAINT fk_cat_ing_usuario
        FOREIGN KEY (id_usuario) REFERENCES Cuenta(id_usuario)
        ON DELETE CASCADE
);

CREATE TABLE Categoria_gastos (
    id_cat_gas SERIAL PRIMARY KEY,
    id_usuario INTEGER NOT NULL,
    nombre VARCHAR(30) NOT NULL,
    color VARCHAR(30),
    CONSTRAINT uq_cat_gas_usuario_nombre UNIQUE (id_usuario, nombre),
    CONSTRAINT fk_cat_gas_usuario
        FOREIGN KEY (id_usuario) REFERENCES Cuenta(id_usuario)
        ON DELETE CASCADE
);

CREATE TABLE Transacciones_ingresos (
    id_trans_ing SERIAL PRIMARY KEY,
    id_cat_ing INTEGER NOT NULL,
    metodo_pago_ing VARCHAR(20),
    monto_ing DECIMAL(12, 2) NOT NULL,
    descripcion_ing VARCHAR(40),
    fecha_ing DATE NOT NULL,
    nota_ing TEXT,
    comprobante_ing TEXT,
    CONSTRAINT fk_trans_ing_categoria
        FOREIGN KEY (id_cat_ing) REFERENCES Categoria_ingresos(id_cat_ing)
        ON DELETE RESTRICT
);

CREATE TABLE Transacciones_gastos (
    id_trans_gas SERIAL PRIMARY KEY, -- En el diagrama aparece como id_trans_ing
    id_cat_gas INTEGER NOT NULL,
    metodo_pago VARCHAR(20),
    monto DECIMAL(12, 2) NOT NULL,
    descripcion VARCHAR(40),
    fecha DATE NOT NULL,
    nota TEXT,
    comprobante TEXT,
    CONSTRAINT fk_trans_gas_categoria
        FOREIGN KEY (id_cat_gas) REFERENCES Categoria_gastos(id_cat_gas)
        ON DELETE RESTRICT
);

CREATE TABLE Presupuestos (
    id_presupuesto SERIAL PRIMARY KEY,
    id_usuario INTEGER NOT NULL,
    id_cat_gas INT UNIQUE NOT NULL,
    nombre VARCHAR(40) NOT NULL,
    monto_limite DECIMAL(12, 2) NOT NULL,
    periodo VARCHAR(20) NOT NULL DEFAULT 'MENSUAL',
    mes_inicio DATE NOT NULL,
    descripcion_pre TEXT,
    CONSTRAINT fk_presupuestos_usuario
        FOREIGN KEY (id_usuario) REFERENCES Cuenta(id_usuario)
        ON DELETE CASCADE,
    CONSTRAINT fk_presupuestos_categoria
        FOREIGN KEY (id_cat_gas) REFERENCES Categoria_gastos(id_cat_gas)
        ON DELETE CASCADE
);

CREATE TABLE Consejo_financiero (
    id_consejo SERIAL PRIMARY KEY,
    id_cat_gas INTEGER,
    titulo VARCHAR(80) NOT NULL,
    contenido TEXT NOT NULL,
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    CONSTRAINT fk_consejo_categoria
        FOREIGN KEY (id_cat_gas) REFERENCES Categoria_gastos(id_cat_gas)
        ON DELETE SET NULL
);
