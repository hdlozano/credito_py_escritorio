# model/database.py

import mysql.connector
from mysql.connector import Error, pooling
from gestor_creditos.model.logger_config import LoggerManager, LogCategory

# Obtener el logger para la base de datos
logger = LoggerManager.get_logger(LogCategory.DATABASE)

class DatabaseConnection:
    """Clase para gestionar las conexiones a la base de datos"""
    _instance = None
    _pool = None

    @classmethod
    def get_instance(cls):
        """Implementación del patrón Singleton para la gestión de conexiones"""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def create_connection(self, username, password):
        """
        Crea una nueva conexión a la base de datos MySQL usando las credenciales proporcionadas.
        Si existe un pool de conexiones para este usuario, reutiliza una conexión del pool.
        """
        try:
            logger.info(f"Intentando establecer conexión a la base de datos para el usuario: {username}")
            
            # Configuración de la conexión
            config = {
                'host': 'localhost',
                'user': username,
                'password': password,
                'database': 'creditos',
                'port': 3306,
                'raise_on_warnings': True,
                'autocommit': False  # Para manejar transacciones manualmente
            }

            # Crear una nueva conexión
            connection = mysql.connector.connect(**config)
            
            if connection.is_connected():
                db_info = connection.get_server_info()
                logger.info(f"Conexión establecida exitosamente. Versión del servidor: {db_info}")
                return connection
                
        except Error as e:
            logger.error(f"Error al conectar a MySQL: {str(e)}")
            LoggerManager.log_exception(LogCategory.DATABASE, e, "Error durante la conexión a la base de datos")
            return None

    def close_connection(self, connection):
        """Cierra una conexión a la base de datos de manera segura"""
        try:
            if connection and connection.is_connected():
                connection.close()
                logger.info("Conexión cerrada exitosamente")
        except Error as e:
            logger.error(f"Error al cerrar la conexión: {str(e)}")
            LoggerManager.log_exception(LogCategory.DATABASE, e, "Error al cerrar la conexión")

    def begin_transaction(self, connection):
        """Inicia una transacción"""
        try:
            if connection and connection.is_connected():
                if not connection.in_transaction:
                    connection.start_transaction()
                    logger.debug("Transacción iniciada")
                else:
                    logger.debug("Transacción ya en progreso, se continúa con la transacción actual")
        except Error as e:
            logger.error(f"Error al iniciar transacción: {str(e)}")
            LoggerManager.log_exception(LogCategory.DATABASE, e, "Error al iniciar transacción")
            raise

    def commit_transaction(self, connection):
        """Confirma una transacción"""
        try:
            if connection and connection.is_connected():
                connection.commit()
                logger.debug("Transacción confirmada")
        except Error as e:
            logger.error(f"Error al confirmar transacción: {str(e)}")
            LoggerManager.log_exception(LogCategory.DATABASE, e, "Error al confirmar transacción")
            raise

    def rollback_transaction(self, connection):
        """Revierte una transacción"""
        try:
            if connection and connection.is_connected():
                connection.rollback()
                logger.debug("Transacción revertida")
        except Error as e:
            logger.error(f"Error al revertir transacción: {str(e)}")
            LoggerManager.log_exception(LogCategory.DATABASE, e, "Error al revertir transacción")
            raise

def authenticate_user(username, password):
    """
    Intenta autenticar un usuario creando una conexión a la base de datos
    con las credenciales proporcionadas.
    """
    logger.info(f"Iniciando proceso de autenticación para el usuario: {username}")
    
    db = DatabaseConnection.get_instance()
    connection = db.create_connection(username, password)
    
    if connection:
        db.close_connection(connection)
        logger.info(f"Autenticación exitosa para el usuario: {username}")
        return True
    else:
        logger.warning(f"Autenticación fallida para el usuario: {username}")
        return False