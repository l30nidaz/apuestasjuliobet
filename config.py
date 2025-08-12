import os
from datetime import timedelta

class Config:
    """Configuración base del proyecto"""
    
    # Configuración básica de Flask
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'juliobet-super-secret-key-2024'
    
    # Configuración de MongoDB
    MONGO_URI = os.environ.get('MONGO_URI') or 'mongodb://localhost:27017/juliobet_db'
    
    # Configuración de sesiones
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
    
    # Configuración de archivos
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB máximo para uploads
    
    # Configuración de timezone
    TIMEZONE = 'America/Lima'
    
    # Configuración de paginación
    APUESTAS_POR_PAGINA = 20
    
    # Configuración de estadísticas
    MESES_ESTADISTICAS_DEFAULT = 6
    
    # Configuración de bankroll
    PORCENTAJE_BANKROLL_DEFAULT = 5
    PORCENTAJE_BANKROLL_MAX = 10
    
    # Configuración de exportación
    FORMATOS_EXPORTACION = ['csv', 'excel', 'pdf']
    
    # Casas de apuestas predeterminadas
    CASAS_APUESTAS_DEFAULT = [
        'Bet365',
        'Betsson', 
        '1xBet',
        'Betfair',
        'William Hill',
        'Betway',
        'Codere',
        'Inkabet',
        'Te Apuesto',
        'Betmotion',
        'Doradobet'
    ]
    
    # Deportes predeterminados
    DEPORTES_DEFAULT = [
        {'nombre': 'Fútbol', 'emoji': '⚽'},
        {'nombre': 'Básquet', 'emoji': '🏀'},
        {'nombre': 'Tenis', 'emoji': '🎾'},
        {'nombre': 'Béisbol', 'emoji': '⚾'},
        {'nombre': 'Voleibol', 'emoji': '🏐'},
        {'nombre': 'Fútbol Americano', 'emoji': '🏈'},
        {'nombre': 'Hockey', 'emoji': '🏒'},
        {'nombre': 'Box', 'emoji': '🥊'},
        {'nombre': 'MMA', 'emoji': '🥋'},
        {'nombre': 'E-Sports', 'emoji': '🎮'},
    ]
    
    # Tipos de apuesta predeterminados
    TIPOS_APUESTA_DEFAULT = [
        'Ganador',
        'Handicap',
        'Over/Under',
        'Ambos Equipos Anotan',
        'Resultado Exacto',
        'Primer Tiempo',
        'Doble Oportunidad',
        'Combinada',
        'Sistema'
    ]

class DevelopmentConfig(Config):
    """Configuración para desarrollo"""
    DEBUG = True
    FLASK_ENV = 'development'
    
    # Base de datos de desarrollo
    MONGO_URI = os.environ.get('DEV_MONGO_URI') or 'mongodb://localhost:27017/juliobet_dev_db'
    
    # Logging más detallado
    LOG_LEVEL = 'DEBUG'

class ProductionConfig(Config):
    """Configuración para producción"""
    DEBUG = False
    FLASK_ENV = 'production'
    
    # Base de datos de producción (recomendado MongoDB Atlas)
    MONGO_URI = os.environ.get('PROD_MONGO_URI') or os.environ.get('MONGO_URI')
    
    # Seguridad mejorada
    SECRET_KEY = os.environ.get('SECRET_KEY')
    
    if not SECRET_KEY:
        raise ValueError("No SECRET_KEY set for production config")
    
    # Configuración SSL para MongoDB Atlas
    MONGO_CONNECT = True
    MONGO_SSL = True
    MONGO_SSL_CERT_REQS = 0  # Para Atlas
    
    # Logging para producción
    LOG_LEVEL = 'WARNING'

class TestingConfig(Config):
    """Configuración para testing"""
    TESTING = True
    DEBUG = True
    
    # Base de datos de testing
    MONGO_URI = 'mongodb://localhost:27017/juliobet_test_db'
    
    # Desactivar CSRF para tests
    WTF_CSRF_ENABLED = False

# Diccionario de configuraciones
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}

def get_config():
    """Obtiene la configuración basada en la variable de entorno"""
    config_name = os.environ.get('FLASK_CONFIG', 'default')
    return config.get(config_name, config['default'])

# Configuración de logging
LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'default': {
            'format': '[%(asctime)s] %(levelname)s in %(module)s: %(message)s',
        },
        'detailed': {
            'format': '[%(asctime)s] %(levelname)s in %(module)s [%(pathname)s:%(lineno)d]: %(message)s',
        }
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'level': 'DEBUG',
            'formatter': 'default',
            'stream': 'ext://sys.stdout'
        },
        'file': {
            'class': 'logging.FileHandler',
            'level': 'INFO',
            'formatter': 'detailed',
            'filename': 'juliobet.log',
            'mode': 'a'
        }
    },
    'loggers': {
        '': {
            'level': 'DEBUG',
            'handlers': ['console', 'file']
        }
    }
}

# Configuración de validaciones
VALIDACIONES = {
    'cuota_minima': 1.01,
    'cuota_maxima': 100.0,
    'monto_minimo': 0.01,
    'monto_maximo': 100000.0,
    'longitud_maxima_evento': 200,
    'longitud_maxima_notas': 1000,
    'longitud_maxima_seleccion': 200
}

# Configuración de colores para gráficos
COLORES_GRAFICOS = {
    'primario': 'rgb(37, 99, 235)',
    'secundario': 'rgb(100, 116, 139)', 
    'exito': 'rgb(34, 197, 94)',
    'peligro': 'rgb(239, 68, 68)',
    'advertencia': 'rgb(245, 158, 11)',
    'info': 'rgb(59, 130, 246)'
}

# Mensajes predeterminados
MENSAJES = {
    'apuesta_creada': 'Apuesta agregada exitosamente',
    'apuesta_actualizada': 'Apuesta actualizada exitosamente', 
    'apuesta_eliminada': 'Apuesta eliminada exitosamente',
    'error_generico': 'Ha ocurrido un error inesperado',
    'datos_invalidos': 'Los datos ingresados no son válidos',
    'apuesta_no_encontrada': 'Apuesta no encontrada'
}