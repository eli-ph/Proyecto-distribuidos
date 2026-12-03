import sqlite3
import random
import uuid
from datetime import datetime, date, timedelta

DB_PATH = "registros.db"

ALUMNOS = [
    ("Aguilera Ferrusca Patricio", "4"),
    ("Cadena Palafox Diego Aaron", "5"),
    ("García Venegas Erika Celeste", "2"),
    ("Gutiérrez Chavero David", "3"),
    ("Isidor Ángel Damián", "7"),
    ("Jiménez Enríquez Rubén Pedro", "6"),
    ("Martínez Martínez Iván", "8"),
    ("Medina Vaca Katia Alessandra", "9"),
    ("Portilla Hermenegildo Elizabeth", "1")
]

def generar_fechas_clase(inicio: date, fin: date):
    fechas = []
    actual = inicio
    while actual <= fin:
        if actual.weekday() in (1, 3):
            fechas.append(actual)
        actual += timedelta(days=1)
    return fechas

def poblar_base_datos():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    cursor.executescript("""
        DELETE FROM registros;
        DELETE FROM dispositivos;
        DELETE FROM inscripciones;
        DELETE FROM sesiones;
        DELETE FROM clases;
        DELETE FROM alumnos;
        DELETE FROM sqlite_sequence;
    """)

    cursor.execute(
        "INSERT INTO clases (nombre, descripcion, activo) VALUES (?, ?, 1)",
        ("Sistemas Distribuidos", "Semestre 2027-1 (Martes y Jueves 9-11 hrs)")
    )
    id_clase = cursor.lastrowid

    alumnos_info = []
    for nombre, num_cuenta in ALUMNOS:
        cursor.execute(
            "INSERT INTO alumnos (numero_de_cuenta, nombre, activo) VALUES (?, ?, 1)",
            (num_cuenta, nombre)
        )
        id_alumno = cursor.lastrowid

        cursor.execute(
            "INSERT INTO inscripciones (id_alumno, id_clase, activo) VALUES (?, ?, 1)",
            (id_alumno, id_clase)
        )
        id_inscripcion = cursor.lastrowid

        device_uuid = str(uuid.uuid4())
        cursor.execute(
            "INSERT INTO dispositivos (id_alumno, uuid, activo) VALUES (?, ?, 1)",
            (id_alumno, device_uuid)
        )
        id_dispositivo = cursor.lastrowid

        alumnos_info.append((id_alumno, id_inscripcion, id_dispositivo))

    inicio_semestre = date(2026, 8, 17)
    fin_semestre = date(2026, 12, 2)
    fechas = generar_fechas_clase(inicio_semestre, fin_semestre)

    for f in fechas:
        if random.random() < 0.10:
            continue

        fecha_str = f.strftime("%Y-%m-%d")

        min_inicio = int(random.triangular(0, 60, 5))
        dt_inicio = datetime.combine(f, datetime.min.time()) + timedelta(hours=9, minutes=min_inicio)
        
        dt_max_fin = datetime.combine(f, datetime.min.time()) + timedelta(hours=11)
        dt_min_fin = dt_inicio + timedelta(minutes=30)

        if dt_min_fin >= dt_max_fin:
            dt_fin = dt_max_fin
        else:
            min_disponibles = int((dt_max_fin - dt_min_fin).total_seconds() / 60.0)
            min_extra = int(random.triangular(0, min_disponibles, min_disponibles))
            dt_fin = dt_min_fin + timedelta(minutes=min_extra)

        cursor.execute(
            "INSERT INTO sesiones (id_clase, fecha, hora_inicio, hora_fin, estado) VALUES (?, ?, ?, ?, 'finalizada')",
            (id_clase, fecha_str, dt_inicio.strftime("%H:%M:%S"), dt_fin.strftime("%H:%M:%S"))
        )
        id_sesion = cursor.lastrowid

        for id_alumno, id_inscripcion, id_dispositivo in alumnos_info:
            prob = random.random()

            if prob < 0.83:
                minutos_llegada = random.randint(0, 15)
            elif prob < 0.94:
                minutos_llegada = random.randint(16, 30)
            else:
                minutos_llegada = None

            if minutos_llegada is None:
                cursor.execute(
                    "INSERT INTO registros (id_sesion, id_inscripcion, id_dispositivo, fecha_hora, estado) "
                    "VALUES (?, ?, NULL, NULL, 'falta')",
                    (id_sesion, id_inscripcion)
                )
            else:
                dt_marca = dt_inicio + timedelta(minutes=minutos_llegada)
                fecha_hora_marca = dt_marca.strftime("%Y-%m-%d %H:%M:%S")

                if minutos_llegada <= 15:
                    estado_asistencia = 'asistencia'
                elif minutos_llegada <= 30:
                    estado_asistencia = 'retardo'
                else:
                    estado_asistencia = 'falta'

                cursor.execute(
                    "INSERT INTO registros (id_sesion, id_inscripcion, id_dispositivo, fecha_hora, estado) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (id_sesion, id_inscripcion, id_dispositivo, fecha_hora_marca, estado_asistencia)
                )

    conn.commit()
    conn.close()

if __name__ == "__main__":
    poblar_base_datos()
