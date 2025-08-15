from gestor_creditos.controller.database import DatabaseConnection
from gestor_creditos.model.user import Usuario, Perfil
from gestor_creditos.model.logger_config import LoggerManager, LogCategory
from mysql.connector import Error
from typing import Dict, Optional, Any

class LoginDb:
    def __init__(self):
        # Inicializar el logger cuando se crea la instancia
        self.logger = LoggerManager.get_logger(LogCategory.LOGIN)
        self.db = DatabaseConnection.get_instance()

    def login_user(self, username, password):
        """
        Autentica al usuario y devuelve un objeto Usuario con su perfil si las credenciales son correctas.
        """
        try:
            self.logger.info(f"Iniciando proceso de autenticación para usuario: {username}")
            
            # Primero intentamos conectar a la BD
            connection = self.db.create_connection(username, password)
            
            if connection:
                self.logger.info(f"Conexión establecida exitosamente para usuario: {username}")
                try:
                    cursor = connection.cursor(dictionary=True)
                    
                    # Consulta para obtener los datos del usuario y su perfil
                    query = """
                        SELECT u.*, p.id_perfil, p.description, up.username
                        FROM usuario u
                        JOIN usuarioperfil up ON u.identificacion = up.identificacion
                        JOIN perfil p ON up.id_perfil = p.id_perfil
                        WHERE up.username = %s
                    """
                    
                    self.logger.debug(f"Ejecutando consulta para obtener datos del usuario: {username}")
                    cursor.execute(query, (username,))
                    result = cursor.fetchone()
                    print(f"Resultado de la consulta: {result}")
                    if result:
                        try:
                            # Crear objeto Perfil
                            perfil = Perfil(
                                id_perfil=result['id_perfil'],
                                description=result['description'],
                                username=username
                            )
                            # Almacenar la contraseña en el perfil de manera segura
                            perfil.password = password
                            
                            # Crear objeto Usuario
                            usuario = Usuario(
                                identificacion=str(result['identificacion']),
                                nombre=result['nombre'],
                                apellido=result['apellido'],
                                direccion=result['direccion'],
                                telefono1=result['telefono1'],
                                estado=result['Estado'],
                                perfil=perfil
                            )
                            
                            self.logger.info(f"Login exitoso - Usuario: {usuario.nombre} {usuario.apellido} - Rol: {perfil.description}")
                            return {
                                'success': True,
                                'usuario': usuario,
                                'message': 'Login exitoso'
                            }
                        except KeyError as ke:
                            error_msg = f"Error al crear objetos de dominio: {str(ke)}"
                            self.logger.error(error_msg)
                            LoggerManager.log_exception(LogCategory.LOGIN, ke, "Error en mapeo de datos")
                            return {
                                'success': False,
                                'message': 'Error en el procesamiento de datos de usuario'
                            }
                    else:
                        self.logger.warning(f"Intento de login fallido - Usuario no encontrado: {username}")
                        return {
                            'success': False,
                            'message': 'Usuario no encontrado'
                        }
                        
                except Error as e:
                    LoggerManager.log_exception(
                        LogCategory.LOGIN, 
                        e, 
                        f"Error en consulta SQL para usuario: {username}"
                    )
                    return {
                        'success': False,
                        'message': f'Error en la consulta: {str(e)}'
                    }
                finally:
                    if cursor:
                        cursor.close()
                    if connection:
                        self.db.close_connection(connection)
                        self.logger.info(f"Conexión cerrada para usuario: {username}")
            else:
                self.logger.error(f"Fallo en la conexión a la base de datos - Usuario: {username}")
                return {
                    'success': False,
                    'message': 'Credenciales inválidas'
                }
        except Exception as e:
            LoggerManager.log_exception(
                LogCategory.LOGIN, 
                e, 
                f"Error no esperado durante el proceso de login para usuario: {username}"
            )
            return {
                'success': False,
                'message': 'Error interno del sistema'
            }