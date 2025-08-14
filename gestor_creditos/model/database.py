# model/database.py

import mysql.connector
from mysql.connector import Error
from .logger_config import LoggerManager, LogCategory

# Obtener el logger para la base de datos
logger = LoggerManager.get_logger(LogCategory.DATABASE)
def create_connection(username, password):
    """Crea una conexión a la base de datos MySQL usando las credenciales proporcionadas."""
    try:
        logger.info(f"Intentando establecer conexión a la base de datos para el usuario: {username}")
        
        connection = mysql.connector.connect(
            host='localhost',        # O la IP de tu servidor de base de datos
            user=username,           # El usuario que el usuario escribió en el login
            password=password,       # La contraseña que el usuario escribió
            database='creditos',     # El nombre de tu base de datos (esquema)
            port=3306                # El puerto por defecto de MySQL
        )
        
        if connection.is_connected():
            db_info = connection.get_server_info()
            logger.info(f"Conexión establecida exitosamente. Versión del servidor: {db_info}")
            return connection
            
    except Error as e:
        logger.error(f"Error al conectar a MySQL: {str(e)}")
        LoggerManager.log_exception(LogCategory.DATABASE, e, "Error durante la conexión a la base de datos")
        return None

# --- CORRECCIÓN 2 ---
# Ahora esta función es más clara sobre lo que hace.
def authenticate_user(username, password):
    """
    Intenta autenticar a un usuario creando una conexión a la base de datos
    con las credenciales que proporcionó.
    """
    logger.info(f"Iniciando proceso de autenticación para el usuario: {username}")
    
    connection = create_connection(username, password)
    
    # La lógica de autenticación es simplemente si la conexión tuvo éxito o no.
    if connection:
        # Si la conexión fue exitosa, cerramos la conexión de prueba
        # y devolvemos True.
        connection.close()
        logger.info(f"Autenticación exitosa para el usuario: {username}")
        return True
    else:
        # Si create_connection devolvió None (por un error), la autenticación falla.
        logger.warning(f"Autenticación fallida para el usuario: {username}")
        return False