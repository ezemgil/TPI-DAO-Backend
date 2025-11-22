import sqlite3
import random
from datetime import datetime, timedelta
from faker import Faker

# Configuración
DB_PATH = 'src/db/clinica-medica.db'
fake = Faker('es_AR')  # Español de Argentina
random.seed(42)  # Para resultados reproducibles

# Configuración del sistema
DURACION_TURNO_MINUTOS = 30
NUM_MEDICOS = 5
NUM_PACIENTES = 50
MESES_PASADOS = 2
MESES_FUTUROS = 3

# Especialidades médicas comunes
ESPECIALIDADES = [
    'Cardiología',
    'Pediatría',
    'Traumatología',
    'Dermatología',
    'Ginecología',
    'Oftalmología',
    'Neurología',
    'Medicina General'
]

# Horarios de trabajo típicos
DIAS_SEMANA = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes']
HORARIOS_TRABAJO = [
    ('08:00', '12:00'),
    ('14:00', '18:00'),
    ('09:00', '13:00'),
    ('15:00', '19:00')
]

def conectar_db():
    """Conecta a la base de datos"""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def generar_email(nombre, apellido):
    """Genera un email realista"""
    dominios = ['gmail.com', 'hotmail.com', 'yahoo.com.ar', 'outlook.com']
    nombre_limpio = nombre.lower().replace(' ', '.')
    apellido_limpio = apellido.lower().replace(' ', '')
    return f"{nombre_limpio}.{apellido_limpio}@{random.choice(dominios)}"

def generar_telefono():
    """Genera un teléfono argentino"""
    cod_area = random.choice(['351', '11', '341', '343', '223'])
    numero = ''.join([str(random.randint(0, 9)) for _ in range(7)])
    return f"+54 {cod_area} {numero}"

def insertar_especialidades(conn):
    """Inserta especialidades médicas"""
    cursor = conn.cursor()
    especialidades_ids = []
    
    for especialidad in ESPECIALIDADES:
        cursor.execute(
            "INSERT INTO especialidades (nombre) VALUES (?)",
            (especialidad,)
        )
        especialidades_ids.append(cursor.lastrowid)
    
    conn.commit()
    print(f"✓ {len(especialidades_ids)} especialidades creadas")
    return especialidades_ids

def insertar_medicos(conn, especialidades_ids):
    """Inserta médicos con especialidades"""
    cursor = conn.cursor()
    medicos_ids = []
    
    # Obtener localidades para Córdoba
    cursor.execute("""
        SELECT id_localidad FROM localidades 
        WHERE id_provincia = 7 
        ORDER BY RANDOM() 
        LIMIT ?
    """, (NUM_MEDICOS,))
    localidades = [row[0] for row in cursor.fetchall()]
    
    for i in range(NUM_MEDICOS):
        nombre = fake.first_name()
        apellido = fake.last_name()
        nro_documento = str(random.randint(20000000, 45000000))
        matricula = f"MP-{random.randint(1000, 9999)}"
        email = generar_email(nombre, apellido)
        telefono = generar_telefono()
        
        # Biografía realista
        anos_experiencia = random.randint(5, 25)
        biografia = f"Médico especialista con {anos_experiencia} años de experiencia. "
        biografia += "Egresado de la Universidad Nacional de Córdoba. "
        biografia += "Comprometido con la atención de calidad y el trato humano."
        
        cursor.execute("""
            INSERT INTO medicos 
            (id_tipo_documento, nro_documento, nombre, apellido, telefono, 
             email, matricula, biografia, id_localidad)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (1, nro_documento, nombre, apellido, telefono, 
              email, matricula, biografia, localidades[i]))
        
        medico_id = cursor.lastrowid
        medicos_ids.append(medico_id)
        
        # Asignar 1-3 especialidades por médico
        num_especialidades = random.randint(1, 3)
        especialidades_medico = random.sample(especialidades_ids, num_especialidades)
        
        for esp_id in especialidades_medico:
            cursor.execute("""
                INSERT INTO medicos_especialidades (id_medico, id_especialidad)
                VALUES (?, ?)
            """, (medico_id, esp_id))
    
    conn.commit()
    print(f"✓ {len(medicos_ids)} médicos creados")
    return medicos_ids

def horarios_se_solapan(h1_desde, h1_hasta, h2_desde, h2_hasta):
    """Verifica si dos rangos horarios se solapan"""
    inicio1 = datetime.strptime(h1_desde, '%H:%M')
    fin1 = datetime.strptime(h1_hasta, '%H:%M')
    inicio2 = datetime.strptime(h2_desde, '%H:%M')
    fin2 = datetime.strptime(h2_hasta, '%H:%M')
    
    return inicio1 < fin2 and inicio2 < fin1

def insertar_horarios_medicos(conn, medicos_ids):
    """Inserta horarios de atención para cada médico sin solapamientos"""
    cursor = conn.cursor()
    
    for medico_id in medicos_ids:
        # Cada médico tiene 2-4 días de atención
        num_dias = random.randint(2, 4)
        dias_seleccionados = random.sample(DIAS_SEMANA, num_dias)
        
        for dia in dias_seleccionados:
            # Horarios asignados para este día (para verificar solapamiento)
            horarios_dia = []
            
            # 1-2 bloques horarios por día
            num_bloques = random.randint(1, 2)
            intentos = 0
            max_intentos = 10
            
            while len(horarios_dia) < num_bloques and intentos < max_intentos:
                hora_desde, hora_hasta = random.choice(HORARIOS_TRABAJO)
                
                # Verificar que no se solape con horarios existentes del mismo día
                solapa = False
                for h_desde, h_hasta in horarios_dia:
                    if horarios_se_solapan(hora_desde, hora_hasta, h_desde, h_hasta):
                        solapa = True
                        break
                
                if not solapa:
                    # Insertar horario
                    cursor.execute("""
                        INSERT INTO horarios (dia_semana, hora_desde, hora_hasta)
                        VALUES (?, ?, ?)
                    """, (dia, hora_desde, hora_hasta))
                    
                    horario_id = cursor.lastrowid
                    
                    # Asociar con médico
                    cursor.execute("""
                        INSERT INTO horarios_medicos (id_medico, id_horario)
                        VALUES (?, ?)
                    """, (medico_id, horario_id))
                    
                    horarios_dia.append((hora_desde, hora_hasta))
                
                intentos += 1
    
    conn.commit()
    print(f"✓ Horarios asignados a médicos (sin solapamientos)")

def insertar_pacientes(conn):
    """Inserta pacientes"""
    cursor = conn.cursor()
    pacientes_ids = []
    
    # Obtener localidades para Córdoba
    cursor.execute("""
        SELECT id_localidad FROM localidades 
        WHERE id_provincia = 7 
        ORDER BY RANDOM() 
        LIMIT ?
    """, (NUM_PACIENTES,))
    localidades = [row[0] for row in cursor.fetchall()]
    
    for i in range(NUM_PACIENTES):
        nombre = fake.first_name()
        apellido = fake.last_name()
        nro_documento = str(random.randint(10000000, 45000000))
        email = generar_email(nombre, apellido)
        telefono = generar_telefono()
        
        # Dirección
        calle = fake.street_name()
        nro_calle = str(random.randint(100, 9999))
        
        # Fecha de nacimiento (18-85 años)
        edad = random.randint(18, 85)
        fecha_nacimiento = (datetime.now() - timedelta(days=edad*365)).strftime('%Y-%m-%d')
        
        cursor.execute("""
            INSERT INTO pacientes 
            (id_tipo_documento, nro_documento, nombre, apellido, telefono,
             email, calle, nro_calle, id_localidad, fecha_nacimiento)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (1, nro_documento, nombre, apellido, telefono,
              email, calle, nro_calle, localidades[i], fecha_nacimiento))
        
        pacientes_ids.append(cursor.lastrowid)
    
    conn.commit()
    print(f"✓ {len(pacientes_ids)} pacientes creados")
    return pacientes_ids

def obtener_horarios_medico(conn, medico_id):
    """Obtiene los horarios disponibles de un médico"""
    cursor = conn.cursor()
    cursor.execute("""
        SELECT h.dia_semana, h.hora_desde, h.hora_hasta
        FROM horarios h
        JOIN horarios_medicos hm ON h.id_horario = hm.id_horario
        WHERE hm.id_medico = ?
    """, (medico_id,))
    return cursor.fetchall()

def dia_semana_a_numero(dia):
    """Convierte nombre de día a número (0=Lunes, 4=Viernes)"""
    dias = {'Lunes': 0, 'Martes': 1, 'Miércoles': 2, 'Jueves': 3, 'Viernes': 4}
    return dias.get(dia, 0)

def generar_turnos_slot(fecha, hora_desde, hora_hasta):
    """Genera slots de turnos en un rango horario"""
    slots = []
    hora_actual = datetime.strptime(hora_desde, '%H:%M')
    hora_fin = datetime.strptime(hora_hasta, '%H:%M')
    
    while hora_actual < hora_fin:
        slots.append(hora_actual.strftime('%H:%M'))
        hora_actual += timedelta(minutes=DURACION_TURNO_MINUTOS)
    
    return slots

def insertar_turnos(conn, medicos_ids, pacientes_ids):
    """Inserta turnos: 2 meses pasados + 3 meses futuros"""
    cursor = conn.cursor()
    
    # Obtener IDs de estados
    cursor.execute("SELECT id_estado_turno, nombre FROM estados_turno")
    estados = {nombre: id_estado for id_estado, nombre in cursor.fetchall()}
    
    # Obtener especialidades por médico
    medicos_especialidades = {}
    for medico_id in medicos_ids:
        cursor.execute("""
            SELECT id_especialidad FROM medicos_especialidades
            WHERE id_medico = ?
        """, (medico_id,))
        medicos_especialidades[medico_id] = [row[0] for row in cursor.fetchall()]
    
    turnos_creados = 0
    # Rango: 2 meses atrás hasta 3 meses adelante
    fecha_inicio = datetime.now() - timedelta(days=60)
    fecha_fin = datetime.now() + timedelta(days=90)  # 3 meses = ~90 días
    
    # Para cada médico
    for medico_id in medicos_ids:
        horarios = obtener_horarios_medico(conn, medico_id)
        
        # Para cada día en el rango
        fecha_actual = fecha_inicio
        while fecha_actual <= fecha_fin:
            dia_semana_num = fecha_actual.weekday()
            dia_semana_nombre = DIAS_SEMANA[dia_semana_num] if dia_semana_num < 5 else None
            
            if not dia_semana_nombre:
                fecha_actual += timedelta(days=1)
                continue
            
            # Verificar si el médico trabaja este día
            horarios_dia = [h for h in horarios if h[0] == dia_semana_nombre]
            
            for _, hora_desde, hora_hasta in horarios_dia:
                slots = generar_turnos_slot(fecha_actual.strftime('%Y-%m-%d'), 
                                           hora_desde, hora_hasta)
                
                # Llenar aleatoriamente 50-80% de los slots
                num_turnos = int(len(slots) * random.uniform(0.5, 0.8))
                slots_ocupados = random.sample(slots, num_turnos)
                
                for hora in slots_ocupados:
                    # Paciente aleatorio
                    paciente_id = random.choice(pacientes_ids)
                    
                    # Especialidad del médico
                    especialidad_id = random.choice(medicos_especialidades[medico_id])
                    
                    # Estado del turno (distribución realista)
                    # Turnos pasados: mayoría Atendido, algunos Ausente/Cancelado
                    # Turnos futuros: mayoría Pendiente o Confirmado
                    if fecha_actual < datetime.now():
                        estado = random.choices(
                            [estados['Atendido'], estados['Ausente'], estados['Cancelado']],
                            weights=[0.80, 0.12, 0.08]
                        )[0]
                    else:
                        estado = random.choices(
                            [estados['Pendiente'], estados['Confirmado'], estados['Cancelado']],
                            weights=[0.50, 0.40, 0.10]
                        )[0]
                    
                    # Observaciones ocasionales
                    observaciones = None
                    if random.random() < 0.3:
                        obs_opciones = [
                            'Primera consulta',
                            'Control de rutina',
                            'Seguimiento',
                            'Paciente con dolor agudo',
                            'Consulta por estudios',
                            'Control post-operatorio'
                        ]
                        observaciones = random.choice(obs_opciones)
                    
                    # Recordatorio enviado para turnos confirmados futuros
                    reminder_sent = 0
                    reminder_sent_at = None
                    if estado == estados['Confirmado'] and fecha_actual > datetime.now():
                        if random.random() < 0.7:
                            reminder_sent = 1
                            reminder_sent_at = (fecha_actual - timedelta(days=1)).isoformat()
                    
                    try:
                        cursor.execute("""
                            INSERT INTO turnos 
                            (id_paciente, id_medico, id_especialidad, id_estado_turno,
                             fecha, hora, observaciones, reminder_sent, reminder_sent_at)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """, (paciente_id, medico_id, especialidad_id, estado,
                              fecha_actual.strftime('%Y-%m-%d'), hora, 
                              observaciones, reminder_sent, reminder_sent_at))
                        turnos_creados += 1
                    except sqlite3.IntegrityError:
                        # Turno duplicado, ignorar
                        pass
            
            fecha_actual += timedelta(days=1)
    
    conn.commit()
    print(f"✓ {turnos_creados} turnos creados")
    return turnos_creados

def insertar_historias_clinicas(conn):
    """Inserta historias clínicas para TODOS los turnos atendidos"""
    cursor = conn.cursor()
    
    # Obtener TODOS los turnos atendidos
    cursor.execute("""
        SELECT t.id_turno, t.id_paciente, t.fecha
        FROM turnos t
        JOIN estados_turno e ON t.id_estado_turno = e.id_estado_turno
        WHERE e.nombre = 'Atendido'
    """)
    turnos_atendidos = cursor.fetchall()
    
    observaciones_clinicas = [
        'Paciente presenta evolución favorable. Se recomienda continuar con tratamiento.',
        'Control de rutina. Signos vitales normales. TA: 120/80, FC: 72 lpm.',
        'Se observa mejoría significativa respecto a consulta anterior.',
        'Paciente refiere molestias menores. Se ajusta medicación.',
        'Se solicitan estudios complementarios: análisis de sangre completo.',
        'Evolución satisfactoria. Próximo control en 30 días.',
        'Se indica reposo relativo y tratamiento sintomático.',
        'Paciente estable. Continuar con plan terapéutico actual.',
        'Control post-tratamiento. Resultados dentro de parámetros normales.',
        'Se observa respuesta positiva al tratamiento indicado.',
        'Paciente asintomático. Alta médica. Control opcional en 60 días.',
        'Se indica interconsulta con especialista para evaluación complementaria.'
    ]
    
    historias_creadas = 0
    for _, paciente_id, fecha in turnos_atendidos:
        observacion = random.choice(observaciones_clinicas)
        
        try:
            cursor.execute("""
                INSERT INTO historias_clinicas (id_paciente, fecha, observaciones)
                VALUES (?, ?, ?)
            """, (paciente_id, fecha, observacion))
            historias_creadas += 1
        except sqlite3.IntegrityError as e:
            print(f"   ⚠ Error al crear historia clínica: {e}")
    
    conn.commit()
    print(f"✓ {historias_creadas} historias clínicas creadas")

def insertar_recetas(conn):
    """Inserta recetas para 70% de los turnos atendidos"""
    cursor = conn.cursor()
    
    # Obtener TODOS los turnos atendidos
    cursor.execute("""
        SELECT t.id_turno, t.id_paciente, t.id_medico
        FROM turnos t
        JOIN estados_turno e ON t.id_estado_turno = e.id_estado_turno
        WHERE e.nombre = 'Atendido'
        ORDER BY RANDOM()
    """)
    todos_turnos = cursor.fetchall()
    
    # Generar recetas para el 70% de los turnos atendidos
    turnos_con_receta = int(len(todos_turnos) * 0.7)
    turnos_atendidos = todos_turnos[:turnos_con_receta]
    
    medicamentos = [
        'Ibuprofeno 600mg - 1 comp. cada 8hs por 5 días',
        'Amoxicilina 500mg - 1 comp. cada 12hs por 7 días',
        'Paracetamol 500mg - 1 comp. cada 6hs si fiebre',
        'Omeprazol 20mg - 1 comp. en ayunas por 14 días',
        'Losartán 50mg - 1 comp. por día',
        'Atorvastatina 20mg - 1 comp. por la noche',
        'Metformina 850mg - 1 comp. con almuerzo y cena',
        'Aspirina 100mg - 1 comp. por día después del desayuno',
        'Diclofenac 75mg - 1 comp. cada 12hs por 3 días',
        'Cetirizina 10mg - 1 comp. por día por 7 días',
        'Azitromicina 500mg - 1 comp. por día por 3 días',
        'Salbutamol inhalador - 2 puff cada 6hs si necesario'
    ]
    
    recetas_creadas = 0
    for turno_id, paciente_id, medico_id in turnos_atendidos:
        # Receta con 1-3 medicamentos
        num_medicamentos = random.randint(1, 3)
        detalle_receta = "\n".join(random.sample(medicamentos, num_medicamentos))
        detalle_receta += "\n\nIndicaciones generales:"
        detalle_receta += "\n- Tomar con alimentos"
        detalle_receta += "\n- No suspender el tratamiento sin consultar"
        detalle_receta += "\n- Consultar ante cualquier reacción adversa"
        detalle_receta += "\n- Evitar automedicación"
        
        try:
            cursor.execute("""
                INSERT INTO recetas (id_paciente, id_medico, id_turno, detalle)
                VALUES (?, ?, ?, ?)
            """, (paciente_id, medico_id, turno_id, detalle_receta))
            recetas_creadas += 1
        except sqlite3.IntegrityError as e:
            print(f"   ⚠ Error al crear receta para turno {turno_id}: {e}")
    
    conn.commit()
    print(f"✓ {recetas_creadas} recetas creadas ({recetas_creadas}/{len(todos_turnos)} turnos atendidos = {(recetas_creadas/len(todos_turnos)*100):.0f}%)")

def generar_estadisticas(conn):
    """Muestra estadísticas de los datos generados"""
    cursor = conn.cursor()
    
    print("\n" + "="*60)
    print("ESTADÍSTICAS DE LA BASE DE DATOS")
    print("="*60)
    
    # Resumen general
    cursor.execute("SELECT COUNT(*) FROM turnos")
    total_turnos = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM turnos WHERE fecha < date('now')")
    turnos_pasados = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM turnos WHERE fecha >= date('now')")
    turnos_futuros = cursor.fetchone()[0]
    
    print(f"\n📅 Distribución temporal de turnos:")
    print(f"   Total: {total_turnos}")
    print(f"   Pasados (últimos 2 meses): {turnos_pasados}")
    print(f"   Futuros (próximos 3 meses): {turnos_futuros}")
    
    # Turnos por médico
    print("\n📊 Turnos por médico:")
    cursor.execute("""
        SELECT m.nombre || ' ' || m.apellido as medico, COUNT(*) as total
        FROM turnos t
        JOIN medicos m ON t.id_medico = m.id_medico
        GROUP BY m.id_medico
        ORDER BY total DESC
    """)
    for medico, total in cursor.fetchall():
        print(f"   {medico}: {total} turnos")
    
    # Turnos por especialidad
    print("\n📊 Turnos por especialidad:")
    cursor.execute("""
        SELECT e.nombre, COUNT(*) as total
        FROM turnos t
        JOIN especialidades e ON t.id_especialidad = e.id_especialidad
        GROUP BY e.id_especialidad
        ORDER BY total DESC
    """)
    for especialidad, total in cursor.fetchall():
        print(f"   {especialidad}: {total} turnos")
    
    # Turnos por estado
    print("\n📊 Turnos por estado:")
    cursor.execute("""
        SELECT e.nombre, COUNT(*) as total
        FROM turnos t
        JOIN estados_turno e ON t.id_estado_turno = e.id_estado_turno
        GROUP BY e.id_estado_turno
        ORDER BY total DESC
    """)
    for estado, total in cursor.fetchall():
        print(f"   {estado}: {total} turnos")
    
    # Estadísticas de asistencia
    cursor.execute("""
        SELECT 
            SUM(CASE WHEN e.nombre = 'Atendido' THEN 1 ELSE 0 END) as atendidos,
            SUM(CASE WHEN e.nombre = 'Ausente' THEN 1 ELSE 0 END) as ausentes,
            COUNT(*) as total
        FROM turnos t
        JOIN estados_turno e ON t.id_estado_turno = e.id_estado_turno
        WHERE t.fecha < date('now')
    """)
    atendidos, ausentes, total = cursor.fetchone()
    if total > 0:
        tasa_asistencia = (atendidos / total) * 100
        tasa_ausencia = (ausentes / total) * 100
        print(f"\n📊 Tasas de asistencia (turnos pasados):")
        print(f"   Asistencia: {tasa_asistencia:.1f}% ({atendidos}/{total})")
        print(f"   Ausencia: {tasa_ausencia:.1f}% ({ausentes}/{total})")
    
    # Recetas generadas
    cursor.execute("SELECT COUNT(*) FROM recetas")
    total_recetas = cursor.fetchone()[0]
    print(f"\n📄 Recetas generadas: {total_recetas}")
    
    # Historias clínicas
    cursor.execute("SELECT COUNT(*) FROM historias_clinicas")
    total_historias = cursor.fetchone()[0]
    print(f"📋 Historias clínicas: {total_historias}")
    
    # Recordatorios enviados
    cursor.execute("SELECT COUNT(*) FROM turnos WHERE reminder_sent = 1")
    total_recordatorios = cursor.fetchone()[0]
    print(f"📧 Recordatorios enviados: {total_recordatorios}")
    
    print("\n" + "="*60)

def main():
    """Función principal"""
    print("🏥 Iniciando población de base de datos...")
    print(f"📁 Ruta: {DB_PATH}\n")
    
    try:
        conn = conectar_db()
        
        # 1. Especialidades
        especialidades_ids = insertar_especialidades(conn)
        
        # 2. Médicos
        medicos_ids = insertar_medicos(conn, especialidades_ids)
        
        # 3. Horarios de médicos
        insertar_horarios_medicos(conn, medicos_ids)
        
        # 4. Pacientes
        pacientes_ids = insertar_pacientes(conn)
        
        # 5. Turnos
        insertar_turnos(conn, medicos_ids, pacientes_ids)
        
        # 6. Historias clínicas
        insertar_historias_clinicas(conn)
        
        # 7. Recetas
        insertar_recetas(conn)
        
        # 8. Estadísticas
        generar_estadisticas(conn)
        
        conn.close()
        print("\n✅ Base de datos poblada exitosamente!")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        raise

if __name__ == "__main__":
    main()