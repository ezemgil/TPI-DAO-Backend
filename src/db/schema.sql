PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS provincias (
    id_provincia INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS localidades (
    id_localidad INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    id_provincia INTEGER NOT NULL,
    FOREIGN KEY (id_provincia) REFERENCES provincias(id_provincia)
);

CREATE TABLE IF NOT EXISTS tipo_documentos (
    id_tipo_documento INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS pacientes (
    id_paciente INTEGER PRIMARY KEY AUTOINCREMENT,
    id_tipo_documento INTEGER NOT NULL,
    nro_documento TEXT NOT NULL,
    nombre TEXT NOT NULL,
    apellido TEXT NOT NULL,
    telefono TEXT,
    email TEXT,
    calle TEXT,
    nro_calle TEXT,
    id_localidad INTEGER NOT NULL,
    fecha_nacimiento TEXT,
    FOREIGN KEY (id_tipo_documento) REFERENCES tipo_documentos(id_tipo_documento),
    FOREIGN KEY (id_localidad) REFERENCES localidades(id_localidad)
);

CREATE TABLE IF NOT EXISTS medicos (
    id_medico INTEGER PRIMARY KEY AUTOINCREMENT,
    id_tipo_documento INTEGER NOT NULL,
    nro_documento TEXT NOT NULL,
    nombre TEXT NOT NULL,
    apellido TEXT NOT NULL,
    telefono TEXT,
    email TEXT,
    img_url TEXT,
    matricula TEXT NOT NULL,
    biografia TEXT,
    id_localidad INTEGER NOT NULL,
    FOREIGN KEY (id_tipo_documento) REFERENCES tipo_documentos(id_tipo_documento),
    FOREIGN KEY (id_localidad) REFERENCES localidades(id_localidad)
);

CREATE TABLE IF NOT EXISTS especialidades (
    id_especialidad INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS medicos_especialidades (
    id_medico INTEGER NOT NULL,
    id_especialidad INTEGER NOT NULL,
    PRIMARY KEY (id_medico, id_especialidad),
    FOREIGN KEY (id_medico) REFERENCES medicos(id_medico),
    FOREIGN KEY (id_especialidad) REFERENCES especialidades(id_especialidad)
);

CREATE TABLE IF NOT EXISTS horarios (
    id_horario INTEGER PRIMARY KEY AUTOINCREMENT,
    dia_semana TEXT NOT NULL,
    hora_desde TEXT NOT NULL,
    hora_hasta TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS horarios_medicos (
    id_medico INTEGER NOT NULL,
    id_horario INTEGER NOT NULL,
    PRIMARY KEY (id_medico, id_horario),
    FOREIGN KEY (id_medico) REFERENCES medicos(id_medico),
    FOREIGN KEY (id_horario) REFERENCES horarios(id_horario)
);

CREATE TABLE IF NOT EXISTS estados_turno (
    id_estado_turno INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS turnos (
    id_turno INTEGER PRIMARY KEY AUTOINCREMENT,
    id_paciente INTEGER NOT NULL,
    id_medico INTEGER NOT NULL,
    id_especialidad INTEGER NOT NULL,
    id_estado_turno INTEGER NOT NULL,
    fecha TEXT NOT NULL,
    hora TEXT NOT NULL,
    observaciones TEXT,
    reminder_sent INTEGER DEFAULT 0,
    reminder_sent_at TEXT,
    FOREIGN KEY (id_paciente) REFERENCES pacientes(id_paciente),
    FOREIGN KEY (id_medico) REFERENCES medicos(id_medico),
    FOREIGN KEY (id_especialidad) REFERENCES especialidades(id_especialidad),
    FOREIGN KEY (id_estado_turno) REFERENCES estados_turno(id_estado_turno)
);

CREATE TABLE IF NOT EXISTS historias_clinicas (
    id_historia_clinica INTEGER PRIMARY KEY AUTOINCREMENT,
    id_paciente INTEGER NOT NULL,
    fecha TEXT NOT NULL,
    observaciones TEXT,
    FOREIGN KEY (id_paciente) REFERENCES pacientes(id_paciente)
);

CREATE TABLE IF NOT EXISTS recetas (
    id_receta INTEGER PRIMARY KEY AUTOINCREMENT,
    id_paciente INTEGER NOT NULL,
    id_medico INTEGER NOT NULL,
    id_turno INTEGER NOT NULL,
    detalle TEXT,
    FOREIGN KEY (id_paciente) REFERENCES pacientes(id_paciente),
    FOREIGN KEY (id_medico) REFERENCES medicos(id_medico),
    FOREIGN KEY (id_turno) REFERENCES turnos(id_turno)
);

CREATE UNIQUE INDEX IF NOT EXISTS ux_pacientes_nro_documento ON pacientes(nro_documento);
CREATE UNIQUE INDEX IF NOT EXISTS ux_turnos_medico_fecha_hora ON turnos(id_medico, fecha, hora);
CREATE UNIQUE INDEX IF NOT EXISTS ux_pacientes_tipo_nro ON pacientes(id_tipo_documento, nro_documento);
