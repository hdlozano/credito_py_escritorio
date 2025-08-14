# model/logger_config.py

import logging
from datetime import datetime
import os
from enum import Enum

class LogCategory(Enum):
    """Categorías de log para diferentes partes del sistema"""
    LOGIN = "login"
    DATABASE = "database"
    CREDITOS = "creditos"
    INVERSIONES = "inversiones"
    USUARIOS = "usuarios"
    REPORTES = "reportes"
    CONFIGURACION = "configuracion"
    SISTEMA = "sistema"
    UI = "interfaz"
    TRANSACCIONES = "transacciones"

class LoggerManager:
    """Clase para manejar la configuración y creación de loggers en toda la aplicación.
    Implementa el patrón Singleton para asegurar una única instancia de configuración."""
    
    _loggers = {}  # Diccionario para almacenar las instancias de logger
    _log_level = logging.INFO  # Nivel de log por defecto
    _log_directory = 'logs'    # Directorio por defecto para los logs

    @classmethod
    def configure(cls, log_directory='logs', log_level=logging.INFO):
        """Configura los parámetros globales del sistema de logging"""
        cls._log_directory = log_directory
        cls._log_level = log_level
        
        # Crear el directorio de logs si no existe
        if not os.path.exists(log_directory):
            os.makedirs(log_directory)

    @classmethod
    def setup_logger(cls, category: LogCategory):
        """Configura y retorna un logger para la categoría especificada.
        Si el logger ya existe, retorna la instancia existente."""
        logger_name = category.value

        # Si el logger ya existe, retornarlo
        if logger_name in cls._loggers:
            return cls._loggers[logger_name]

        # Crear el nombre del archivo de log con la fecha
        log_filename = f'{cls._log_directory}/{logger_name}_{datetime.now().strftime("%Y%m%d")}.log'
        
        # Configurar el logger
        logger = logging.getLogger(logger_name)
        logger.setLevel(cls._log_level)

        # Evitar duplicación de handlers
        if not logger.handlers:
            # Crear el manejador de archivo
            file_handler = logging.FileHandler(log_filename, encoding='utf-8')
            file_handler.setLevel(cls._log_level)
            
            # Crear el manejador de consola
            console_handler = logging.StreamHandler()
            console_handler.setLevel(cls._log_level)
            
            # Crear el formato del log
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - [%(levelname)s] - %(message)s'
            )
            
            file_handler.setFormatter(formatter)
            console_handler.setFormatter(formatter)
            
            # Agregar los manejadores al logger
            logger.addHandler(file_handler)
            logger.addHandler(console_handler)

        # Almacenar el logger en el diccionario
        cls._loggers[logger_name] = logger
        
        return logger

    @classmethod
    def get_logger(cls, category: LogCategory):
        """Obtiene un logger para la categoría especificada"""
        return cls.setup_logger(category)

    @classmethod
    def log_exception(cls, category: LogCategory, exception: Exception, context: str = ""):
        """Registra una excepción con su traceback completo."""
        logger = cls.get_logger(category)
        if context:
            logger.error(f"Contexto: {context}")
        logger.exception(f"Excepción capturada: {str(exception)}")

def init_logging():
    """Inicializa la configuración global del sistema de logging.
    Debe llamarse al inicio de la aplicación."""
    LoggerManager.configure(
        log_directory='logs',
        log_level=logging.INFO
    )

# Ejemplo de uso en la aplicación:
"""
# Al inicio de la aplicación:
init_logging()

# En cualquier parte del código:
from model.logger_config import LoggerManager, LogCategory

# Logger para login
login_logger = LoggerManager.get_logger(LogCategory.LOGIN)
login_logger.info("Intento de inicio de sesión")

# Logger para transacciones
trans_logger = LoggerManager.get_logger(LogCategory.TRANSACCIONES)
trans_logger.info("Nueva transacción procesada")

# Logger para manejo de excepciones
try:
    # Alguna operación
    result = some_operation()
except Exception as e:
    LoggerManager.log_exception(
        LogCategory.SISTEMA, 
        e, 
        "Error durante la operación X"
    )
"""