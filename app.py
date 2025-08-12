from flask import Flask, render_template, request, redirect, url_for, jsonify, flash
import sqlite3
from datetime import datetime, timedelta
import os
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

app = Flask(__name__)
app.config['SECRET_KEY'] = 'tu_clave_secreta_aqui'

# Configurar la base de datos SQLite
DATABASE = 'sistbet.db'

def format_datetime(date_value):
    """Función auxiliar para formatear fechas que pueden ser strings o datetime objects"""
    if not date_value:
        return None

    if isinstance(date_value, str):
        try:
            # Intentar parsear diferentes formatos de fecha
            for fmt in ['%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M:%S.%f', '%Y-%m-%d']:
                try:
                    return datetime.strptime(date_value, fmt)
                except ValueError:
                    continue
            return None
        except:
            return None
    elif isinstance(date_value, datetime):
        return date_value
    else:
        return None

def init_db():
    """Inicializar base de datos SQLite"""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    # Crear tabla de apuestas
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS apuestas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            casa_apuestas TEXT NOT NULL,
            fecha DATE NOT NULL,
            deporte TEXT,
            evento TEXT NOT NULL,
            tipo_apuesta TEXT,
            seleccion TEXT,
            cuota REAL NOT NULL,
            monto REAL NOT NULL,
            ganancia_potencial REAL NOT NULL,
            resultado TEXT DEFAULT 'pendiente',
            ganancia REAL DEFAULT 0,
            notas TEXT,
            fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP,
            fecha_actualizacion DATETIME
        )
    ''')

    conn.commit()
    conn.close()
    print("✅ Base de datos SQLite inicializada correctamente")

def get_db_connection():
    """Obtener conexión a la base de datos"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def serialize_doc(doc):
    """Convertir Row de SQLite a diccionario serializable"""
    if doc:
        doc_dict = dict(doc)
        doc_dict['_id'] = str(doc_dict['id'])  # Mantener compatibilidad con templates

        # Formatear fecha normal
        if 'fecha' in doc_dict and doc_dict['fecha']:
            if isinstance(doc_dict['fecha'], str):
                try:
                    date_obj = datetime.strptime(doc_dict['fecha'], '%Y-%m-%d')
                    doc_dict['fecha'] = date_obj.strftime('%Y-%m-%d')
                except:
                    pass

        # Convertir fechas de timestamp a objetos datetime
        if 'fecha_creacion' in doc_dict and doc_dict['fecha_creacion']:
            doc_dict['fecha_creacion'] = format_datetime(doc_dict['fecha_creacion'])

        if 'fecha_actualizacion' in doc_dict and doc_dict['fecha_actualizacion']:
            doc_dict['fecha_actualizacion'] = format_datetime(doc_dict['fecha_actualizacion'])

        return doc_dict
    return doc

def serialize_docs(docs):
    """Convertir lista de documentos"""
    return [serialize_doc(doc) for doc in docs]

# El resto de tu código permanece igual...
@app.route('/')
def dashboard():
    try:
        conn = get_db_connection()

        # Obtener todas las apuestas
        apuestas_raw = conn.execute('SELECT * FROM apuestas ORDER BY fecha DESC').fetchall()
        conn.close()

        apuestas = serialize_docs(apuestas_raw)

        # Calcular estadísticas
        total_apuestas = len(apuestas)
        monto_total = sum(float(apuesta.get('monto', 0)) for apuesta in apuestas)

        ganadas = [a for a in apuestas if a.get('resultado') == 'ganada']
        perdidas = [a for a in apuestas if a.get('resultado') == 'perdida']
        pendientes = [a for a in apuestas if a.get('resultado') == 'pendiente']

        total_ganado = sum(float(a.get('ganancia', 0)) for a in ganadas)
        total_perdido = sum(float(a.get('monto', 0)) for a in perdidas)
        balance = total_ganado - total_perdido

        roi = ((total_ganado - monto_total) / monto_total * 100) if monto_total > 0 else 0

        # Estadísticas por casa de apuestas
        casas_stats = {}
        for apuesta in apuestas:
            casa = apuesta.get('casa_apuestas', 'Sin especificar')
            if casa not in casas_stats:
                casas_stats[casa] = {'total': 0, 'ganadas': 0, 'monto': 0}
            casas_stats[casa]['total'] += 1
            casas_stats[casa]['monto'] += float(apuesta.get('monto', 0))
            if apuesta.get('resultado') == 'ganada':
                casas_stats[casa]['ganadas'] += 1

        # Calcular porcentaje de acierto por casa
        for casa in casas_stats:
            total = casas_stats[casa]['total']
            casas_stats[casa]['porcentaje'] = (casas_stats[casa]['ganadas'] / total * 100) if total > 0 else 0

        stats = {
            'total_apuestas': total_apuestas,
            'monto_total': monto_total,
            'total_ganado': total_ganado,
            'total_perdido': total_perdido,
            'balance': balance,
            'roi': roi,
            'ganadas': len(ganadas),
            'perdidas': len(perdidas),
            'pendientes': len(pendientes),
            'porcentaje_acierto': (len(ganadas) / total_apuestas * 100) if total_apuestas > 0 else 0,
            'casas_stats': casas_stats
        }

        return render_template('dashboard.html', apuestas=apuestas[:10], stats=stats)

    except Exception as e:
        print(f"❌ Error en dashboard: {str(e)}")
        flash(f'Error: {str(e)}', 'error')
        # Retornar página con estadísticas vacías
        return render_template('dashboard.html',
                             apuestas=[],
                             stats={
                                 'total_apuestas': 0,
                                 'monto_total': 0,
                                 'total_ganado': 0,
                                 'total_perdido': 0,
                                 'balance': 0,
                                 'roi': 0,
                                 'ganadas': 0,
                                 'perdidas': 0,
                                 'pendientes': 0,
                                 'porcentaje_acierto': 0,
                                 'casas_stats': {}
                             })

@app.route('/apuestas')
def listar_apuestas():
    try:
        conn = get_db_connection()

        # Filtros
        casa = request.args.get('casa', '')
        resultado = request.args.get('resultado', '')
        fecha_desde = request.args.get('fecha_desde', '')
        fecha_hasta = request.args.get('fecha_hasta', '')
        deporte = request.args.get('deporte', '')

        # Construir query SQL
        query = 'SELECT * FROM apuestas WHERE 1=1'
        params = []

        if casa:
            query += ' AND casa_apuestas LIKE ?'
            params.append(f'%{casa}%')

        if resultado:
            query += ' AND resultado = ?'
            params.append(resultado)

        if deporte:
            query += ' AND deporte LIKE ?'
            params.append(f'%{deporte}%')

        if fecha_desde:
            query += ' AND fecha >= ?'
            params.append(fecha_desde)

        if fecha_hasta:
            query += ' AND fecha <= ?'
            params.append(fecha_hasta)

        query += ' ORDER BY fecha DESC'

        apuestas_raw = conn.execute(query, params).fetchall()

        # Obtener valores únicos para filtros
        casas_unicas = [row[0] for row in conn.execute('SELECT DISTINCT casa_apuestas FROM apuestas WHERE casa_apuestas IS NOT NULL').fetchall()]
        deportes_unicos = [row[0] for row in conn.execute('SELECT DISTINCT deporte FROM apuestas WHERE deporte IS NOT NULL AND deporte != ""').fetchall()]

        conn.close()

        apuestas = serialize_docs(apuestas_raw)

        return render_template('apuestas.html',
                             apuestas=apuestas,
                             casas_unicas=casas_unicas,
                             deportes_unicos=deportes_unicos,
                             filtros={
                                 'casa': casa,
                                 'resultado': resultado,
                                 'fecha_desde': fecha_desde,
                                 'fecha_hasta': fecha_hasta,
                                 'deporte': deporte
                             })
    except Exception as e:
        flash(f'Error al obtener apuestas: {str(e)}', 'error')
        return render_template('apuestas.html',
                             apuestas=[],
                             casas_unicas=[],
                             deportes_unicos=[],
                             filtros={})

@app.route('/nueva_apuesta')
def nueva_apuesta():
    return render_template('nueva_apuesta.html')

@app.route('/agregar_apuesta', methods=['POST'])
def agregar_apuesta():
    try:
        # Calcular ganancia potencial
        monto = float(request.form['monto'])
        cuota = float(request.form['cuota'])
        ganancia_potencial = monto * cuota - monto

        conn = get_db_connection()
        conn.execute('''
            INSERT INTO apuestas (
                casa_apuestas, fecha, deporte, evento, tipo_apuesta,
                seleccion, cuota, monto, ganancia_potencial, notas, fecha_creacion
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            request.form['casa_apuestas'],
            request.form['fecha'],
            request.form.get('deporte', ''),
            request.form['evento'],
            request.form.get('tipo_apuesta', ''),
            request.form.get('seleccion', ''),
            cuota,
            monto,
            ganancia_potencial,
            request.form.get('notas', ''),
            datetime.now()
        ))

        conn.commit()
        conn.close()

        flash('Apuesta agregada exitosamente', 'success')
        return redirect(url_for('listar_apuestas'))
    except Exception as e:
        flash(f'Error al agregar apuesta: {str(e)}', 'error')
        return redirect(url_for('nueva_apuesta'))

@app.route('/editar_apuesta/<int:id>')
def editar_apuesta(id):
    try:
        conn = get_db_connection()
        apuesta_raw = conn.execute('SELECT * FROM apuestas WHERE id = ?', (id,)).fetchone()
        conn.close()

        if not apuesta_raw:
            flash('Apuesta no encontrada', 'error')
            return redirect(url_for('listar_apuestas'))

        apuesta = serialize_doc(apuesta_raw)
        return render_template('editar_apuesta.html', apuesta=apuesta)
    except Exception as e:
        flash(f'Error al obtener apuesta: {str(e)}', 'error')
        return redirect(url_for('listar_apuestas'))

@app.route('/actualizar_apuesta/<int:id>', methods=['POST'])
def actualizar_apuesta(id):
    try:
        monto = float(request.form['monto'])
        cuota = float(request.form['cuota'])
        resultado = request.form['resultado']

        # Calcular ganancia según resultado
        if resultado == 'ganada':
            ganancia = monto * cuota - monto
        else:
            ganancia = -monto if resultado == 'perdida' else 0

        conn = get_db_connection()
        conn.execute('''
            UPDATE apuestas SET
                casa_apuestas = ?, fecha = ?, deporte = ?, evento = ?,
                tipo_apuesta = ?, seleccion = ?, cuota = ?, monto = ?,
                ganancia_potencial = ?, resultado = ?, ganancia = ?,
                notas = ?, fecha_actualizacion = ?
            WHERE id = ?
        ''', (
            request.form['casa_apuestas'],
            request.form['fecha'],
            request.form.get('deporte', ''),
            request.form['evento'],
            request.form.get('tipo_apuesta', ''),
            request.form.get('seleccion', ''),
            cuota,
            monto,
            monto * cuota - monto,
            resultado,
            ganancia,
            request.form.get('notas', ''),
            datetime.now(),
            id
        ))

        conn.commit()
        conn.close()

        flash('Apuesta actualizada exitosamente', 'success')
        return redirect(url_for('listar_apuestas'))
    except Exception as e:
        flash(f'Error al actualizar apuesta: {str(e)}', 'error')
        return redirect(url_for('editar_apuesta', id=id))

@app.route('/eliminar_apuesta/<int:id>')
def eliminar_apuesta(id):
    try:
        conn = get_db_connection()
        conn.execute('DELETE FROM apuestas WHERE id = ?', (id,))
        conn.commit()
        conn.close()

        flash('Apuesta eliminada exitosamente', 'success')
    except Exception as e:
        flash(f'Error al eliminar apuesta: {str(e)}', 'error')

    return redirect(url_for('listar_apuestas'))
"""
@app.route('/estadisticas')
def estadisticas():
    try:
        conn = get_db_connection()
        apuestas_raw = conn.execute('SELECT * FROM apuestas').fetchall()
        conn.close()

        apuestas = serialize_docs(apuestas_raw)

        # Estadísticas por mes
        stats_mensuales = {}
        for apuesta in apuestas:
            fecha_str = apuesta.get('fecha', '')
            if fecha_str:
                try:
                    if isinstance(fecha_str, str):
                        fecha = datetime.strptime(fecha_str, '%Y-%m-%d')
                    else:
                        fecha = fecha_str

                    mes_key = fecha.strftime('%Y-%m')
                    if mes_key not in stats_mensuales:
                        stats_mensuales[mes_key] = {
                            'total_apuestas': 0,
                            'monto_apostado': 0,
                            'ganancia': 0,
                            'ganadas': 0
                        }

                    stats_mensuales[mes_key]['total_apuestas'] += 1
                    stats_mensuales[mes_key]['monto_apostado'] += float(apuesta.get('monto', 0))
                    stats_mensuales[mes_key]['ganancia'] += float(apuesta.get('ganancia', 0))
                    if apuesta.get('resultado') == 'ganada':
                        stats_mensuales[mes_key]['ganadas'] += 1
                except:
                    continue

        # Calcular ROI mensual
        for mes in stats_mensuales:
            monto = stats_mensuales[mes]['monto_apostado']
            ganancia = stats_mensuales[mes]['ganancia']
            stats_mensuales[mes]['roi'] = ((ganancia / monto) * 100) if monto > 0 else 0
            stats_mensuales[mes]['porcentaje_acierto'] = (
                (stats_mensuales[mes]['ganadas'] / stats_mensuales[mes]['total_apuestas']) * 100
            ) if stats_mensuales[mes]['total_apuestas'] > 0 else 0

        return render_template('estadisticas.html', stats_mensuales=stats_mensuales)
    except Exception as e:
        flash(f'Error al obtener estadísticas: {str(e)}', 'error')
        return render_template('estadisticas.html', stats_mensuales={})
"""

# Actualizar la ruta de estadísticas existente
@app.route('/estadisticas')
def estadisticas():
    """Página de estadísticas mejorada"""
    return render_template('estadisticas.html')

@app.route('/api/stats')
def api_stats():
    """API endpoint para estadísticas en tiempo real adaptado a tu BD"""
    try:
        conn = get_db_connection()

        # Obtener todas las apuestas
        apuestas_raw = conn.execute('''
            SELECT * FROM apuestas
            ORDER BY fecha ASC
        ''').fetchall()

        # Obtener estadísticas básicas
        stats_query = conn.execute('''
            SELECT
                COUNT(*) as total,
                SUM(CASE WHEN resultado = 'ganada' THEN 1 ELSE 0 END) as ganadas,
                SUM(CASE WHEN resultado = 'perdida' THEN 1 ELSE 0 END) as perdidas,
                SUM(CASE WHEN resultado = 'pendiente' THEN 1 ELSE 0 END) as pendientes,
                SUM(monto) as monto_total,
                SUM(ganancia) as ganancia_total
            FROM apuestas
        ''').fetchone()

        # Estadísticas por deporte
        deportes_query = conn.execute('''
            SELECT deporte, COUNT(*) as cantidad
            FROM apuestas
            WHERE deporte IS NOT NULL AND deporte != ''
            GROUP BY deporte
            ORDER BY cantidad DESC
        ''').fetchall()

        # Estadísticas por casa de apuestas
        casas_query = conn.execute('''
            SELECT casa_apuestas, COUNT(*) as cantidad
            FROM apuestas
            WHERE casa_apuestas IS NOT NULL
            GROUP BY casa_apuestas
            ORDER BY cantidad DESC
        ''').fetchall()

        # Balance por mes
        balance_mensual_query = conn.execute('''
            SELECT
                strftime('%Y-%m', fecha) as mes,
                COUNT(*) as apuestas,
                SUM(monto) as monto_apostado,
                SUM(ganancia) as ganancia,
                SUM(CASE WHEN resultado = 'ganada' THEN 1 ELSE 0 END) as ganadas,
                AVG(cuota) as cuota_promedio
            FROM apuestas
            WHERE fecha IS NOT NULL
            GROUP BY strftime('%Y-%m', fecha)
            ORDER BY mes ASC
        ''').fetchall()

        # Balance acumulativo por día
        balance_diario_query = conn.execute('''
            SELECT
                fecha,
                SUM(ganancia) as ganancia_dia
            FROM apuestas
            WHERE fecha IS NOT NULL
            GROUP BY fecha
            ORDER BY fecha ASC
        ''').fetchall()

        conn.close()

        # Procesar datos
        apuestas = serialize_docs(apuestas_raw)

        # Convertir estadísticas básicas
        stats = dict(stats_query) if stats_query else {
            'total': 0, 'ganadas': 0, 'perdidas': 0, 'pendientes': 0,
            'monto_total': 0, 'ganancia_total': 0
        }

        # Deportes (convertir a diccionario)
        deportes = {row['deporte']: row['cantidad'] for row in deportes_query} if deportes_query else {}

        # Casas de apuestas
        casas = {row['casa_apuestas']: row['cantidad'] for row in casas_query} if casas_query else {}

        # Balance mensual con cálculos
        evolucion_mensual = []
        for row in balance_mensual_query:
            row_dict = dict(row)
            monto = float(row_dict.get('monto_apostado', 0))
            ganancia = float(row_dict.get('ganancia', 0))
            apuestas_mes = row_dict.get('apuestas', 0)
            ganadas_mes = row_dict.get('ganadas', 0)

            # Calcular ROI y % acierto
            roi = (ganancia / monto * 100) if monto > 0 else 0
            acierto = (ganadas_mes / apuestas_mes * 100) if apuestas_mes > 0 else 0

            evolucion_mensual.append({
                'mes': row_dict['mes'],
                'apuestas': apuestas_mes,
                'ganancia': round(ganancia, 2),
                'roi': round(roi, 1),
                'acierto': round(acierto, 1)
            })

        # Balance acumulativo diario
        balance_diario = []
        balance_acumulado = 0
        for row in balance_diario_query:
            balance_acumulado += float(row['ganancia_dia'])
            balance_diario.append({
                'fecha': row['fecha'],
                'balance': round(balance_acumulado, 2)
            })

        # Calcular rachas
        rachas = calcular_rachas(apuestas)

        # Análisis de cuotas (agrupado por rangos)
        cuotas_analisis = analizar_cuotas(apuestas)

        return jsonify({
            'success': True,
            'resultados': {
                'ganadas': int(stats['ganadas']),
                'perdidas': int(stats['perdidas']),
                'pendientes': int(stats['pendientes'])
            },
            'deportes': deportes,
            'casas': casas,
            'evolucion': evolucion_mensual,
            'balance_diario': balance_diario,
            'rachas': rachas,
            'cuotas': cuotas_analisis,
            'totales': {
                'apuestas': int(stats['total']),
                'monto_apostado': float(stats['monto_total']),
                'ganancia_total': float(stats['ganancia_total'])
            }
        })

    except Exception as e:
        print(f"❌ Error en api_stats: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e),
            'resultados': {'ganadas': 0, 'perdidas': 0, 'pendientes': 0},
            'deportes': {},
            'casas': {},
            'evolucion': [],
            'balance_diario': [],
            'rachas': {'mejor_ganadora': 0, 'peor_perdedora': 0, 'actual': 0},
            'cuotas': [],
            'totales': {'apuestas': 0, 'monto_apostado': 0, 'ganancia_total': 0}
        })

def calcular_rachas(apuestas):
    """Calcular rachas de victorias y derrotas"""
    try:
        # Filtrar solo apuestas resueltas y ordenar por fecha
        resueltas = [a for a in apuestas if a.get('resultado') in ['ganada', 'perdida']]
        resueltas.sort(key=lambda x: x.get('fecha', ''))

        if not resueltas:
            return {'mejor_ganadora': 0, 'peor_perdedora': 0, 'actual': 0}

        mejor_ganadora = 0
        peor_perdedora = 0
        racha_actual = 0
        racha_temporal = 0
        ultimo_resultado = None

        for apuesta in resueltas:
            resultado = apuesta.get('resultado')

            if resultado == ultimo_resultado:
                racha_temporal += 1
            else:
                # Cambió el resultado, evaluar racha anterior
                if ultimo_resultado == 'ganada':
                    mejor_ganadora = max(mejor_ganadora, racha_temporal)
                elif ultimo_resultado == 'perdida':
                    peor_perdedora = max(peor_perdedora, racha_temporal)

                racha_temporal = 1

            ultimo_resultado = resultado

        # Evaluar la última racha
        if ultimo_resultado == 'ganada':
            mejor_ganadora = max(mejor_ganadora, racha_temporal)
            racha_actual = racha_temporal
        elif ultimo_resultado == 'perdida':
            peor_perdedora = max(peor_perdedora, racha_temporal)
            racha_actual = -racha_temporal

        return {
            'mejor_ganadora': mejor_ganadora,
            'peor_perdedora': peor_perdedora,
            'actual': racha_actual
        }

    except Exception as e:
        print(f"Error calculando rachas: {e}")
        return {'mejor_ganadora': 0, 'peor_perdedora': 0, 'actual': 0}

def analizar_cuotas(apuestas):
    """Analizar rendimiento por rangos de cuotas"""
    try:
        rangos = {
            '1.0-1.5': {'total': 0, 'ganadas': 0},
            '1.5-2.0': {'total': 0, 'ganadas': 0},
            '2.0-3.0': {'total': 0, 'ganadas': 0},
            '3.0-5.0': {'total': 0, 'ganadas': 0},
            '5.0+': {'total': 0, 'ganadas': 0}
        }

        for apuesta in apuestas:
            if apuesta.get('resultado') in ['ganada', 'perdida']:
                cuota = float(apuesta.get('cuota', 0))
                resultado = apuesta.get('resultado')

                # Determinar rango
                if cuota < 1.5:
                    rango = '1.0-1.5'
                elif cuota < 2.0:
                    rango = '1.5-2.0'
                elif cuota < 3.0:
                    rango = '2.0-3.0'
                elif cuota < 5.0:
                    rango = '3.0-5.0'
                else:
                    rango = '5.0+'

                rangos[rango]['total'] += 1
                if resultado == 'ganada':
                    rangos[rango]['ganadas'] += 1

        # Convertir a formato para scatter plot
        cuotas_data = []
        for rango, data in rangos.items():
            if data['total'] > 0:
                # Usar punto medio del rango para X
                if rango == '1.0-1.5':
                    x = 1.25
                elif rango == '1.5-2.0':
                    x = 1.75
                elif rango == '2.0-3.0':
                    x = 2.5
                elif rango == '3.0-5.0':
                    x = 4.0
                else:  # 5.0+
                    x = 6.0

                y = (data['ganadas'] / data['total']) * 100
                cuotas_data.append({'x': x, 'y': round(y, 1)})

        return cuotas_data

    except Exception as e:
        print(f"Error analizando cuotas: {e}")
        return []


@app.route('/calculadora')
def calculadora():
    return render_template('calculadora.html')

@app.route('/test-db')
def test_db():
    """Ruta para probar la conexión a SQLite"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM apuestas')
        count = cursor.fetchone()[0]
        conn.close()
        return f"✅ Conexión exitosa a SQLite. Total de apuestas: {count}"
    except Exception as e:
        return f"❌ Error de conexión a SQLite: {str(e)}"

# Inicializar la base de datos al importar
init_db()

if __name__ == '__main__':
    app.run(debug=True)