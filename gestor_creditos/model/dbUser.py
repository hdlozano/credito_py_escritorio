from mysql.connector import Error
from .database import create_connection
from .user import Usuario, Cliente, Inversionista, Perfil
from .logger_config import LoggerManager, LogCategory

class DbUser:
    """Clase para gestionar usuarios en la base de datos"""
    
    def __init__(self):
        self.logger = LoggerManager.get_logger(LogCategory.USUARIOS)
        self._connection = None
        # Las credenciales se obtendrán del usuario logueado a través del ApplicationController

    def create_user(self, usuario: Usuario, username: str, password: str):
        """
        Crea un nuevo usuario en la base de datos con su perfil correspondiente
        """
        try:
            # Si las credenciales son diferentes o no hay conexión, crear una nueva
            if not self._connection or username != self._username:
                self._connection = create_connection(username, password)
                self._username = username
                self._password = password

            if not self._connection:
                self.logger.error("No se pudo establecer conexión para crear usuario")
                return False

            cursor = self._connection.cursor()
            
            try:
                # Iniciar transacción
                self._connection.start_transaction()
                
                # Insertar en la tabla usuario
                query_usuario = """
                    INSERT INTO usuario (identificacion, nombre, apellido, direccion, telefono1, Estado)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """
                values_usuario = (
                    usuario.identificacion,
                    usuario.nombre,
                    usuario.apellido,
                    usuario.direccion,
                    usuario.telefono1,
                    usuario.estado 
                )
                cursor.execute(query_usuario, values_usuario)
                
                # Insertar en la tabla usuarioperfil
                query_perfil = """
                    INSERT INTO usuarioperfil (identificacion, id_perfil, username)
                    VALUES (%s, %s, %s)
                """
                values_perfil = (usuario.identificacion, usuario.perfil.id_perfil, usuario.perfil.username)
                cursor.execute(query_perfil, values_perfil)
                
                # Si es un cliente, insertar en la tabla cliente
                if isinstance(usuario, Cliente):
                    query_cliente = """
                        INSERT INTO cliente (user_identificacion, telefono2, origen, correo, empresa)
                        VALUES (%s, %s, %s, %s, %s)
                    """
                    values_cliente = (
                        usuario.identificacion,
                        usuario.telefono2,
                        usuario.origen,
                        usuario.correo,
                        usuario.empresa
                    )
                    cursor.execute(query_cliente, values_cliente)
                
                # Si es un inversionista, insertar en la tabla inversionista
                elif isinstance(usuario, Inversionista):
                    query_inversionista = """
                        INSERT INTO inversionista (user_identificacion, tipo_usuario, user_name, saldo)
                        VALUES (%s, %s, %s, %s)
                    """
                    values_inversionista = (
                        usuario.identificacion,
                        usuario.tipo_usuario,
                        usuario.user_name,
                        usuario.saldo
                    )
                    cursor.execute(query_inversionista, values_inversionista)
                
                # Confirmar transacción
                self._connection.commit()
                self.logger.info(f"Usuario creado exitosamente: {usuario.nombre} {usuario.apellido}")
                return True
                
            except Error as e:
                self._connection.rollback()
                self.logger.error(f"Error al crear usuario: {str(e)}")
                LoggerManager.log_exception(LogCategory.USUARIOS, e, "Error en la creación de usuario")
                return False
                
            finally:
                cursor.close()
                
        except Exception as e:
            self.logger.error(f"Error inesperado al crear usuario: {str(e)}")
            LoggerManager.log_exception(LogCategory.USUARIOS, e, "Error inesperado en la creación de usuario")
            return False

    def get_user_by_id(self, identificacion: str, username: str, password: str) -> Usuario:
        """
        Obtiene un usuario por su identificación
        """
        try:
            connection = create_connection(username, password)
            if not connection:
                self.logger.error("No se pudo establecer conexión para obtener usuario")
                return None

            cursor = connection.cursor(dictionary=True)
            
            # Consulta base para obtener información del usuario y su perfil
            query = """
                SELECT u.*, p.id_perfil, p.descrption as perfil_descripcion,
                       c.telefono2, c.origen, c.correo, c.empresa,
                       i.tipo_usuario, i.user_name, i.saldo
                FROM usuario u
                JOIN usuarioperfil up ON u.identificacion = up.identificacion
                JOIN perfil p ON up.id_perfil = p.id_perfil
                LEFT JOIN cliente c ON u.identificacion = c.user_identificacion
                LEFT JOIN inversionista i ON u.identificacion = i.user_identificacion
                WHERE u.identificacion = %s
            """
            
            cursor.execute(query, (identificacion,))
            result = cursor.fetchone()
            
            if result:
                # Crear el objeto Perfil
                perfil = Perfil(
                    id_perfil=result['id_perfil'],
                    description=result['perfil_descripcion']
                )
                
                # Si es un cliente (tiene datos en la tabla cliente)
                if result['correo'] is not None:
                    usuario = Cliente(
                        identificacion=str(result['identificacion']),
                        nombre=result['nombre'],
                        apellido=result['apellido'],
                        direccion=result['direccion'],
                        telefono1=result['telefono1'],
                        perfil=perfil,
                        telefono2=result['telefono2'],
                        origen=result['origen'],
                        correo=result['correo'],
                        empresa=result['empresa']
                    )
                
                # Si es un inversionista (tiene datos en la tabla inversionista)
                elif result['user_name'] is not None:
                    usuario = Inversionista(
                        identificacion=str(result['identificacion']),
                        nombre=result['nombre'],
                        apellido=result['apellido'],
                        direccion=result['direccion'],
                        telefono1=result['telefono1'],
                        perfil=perfil,
                        user_name=result['user_name'],
                        saldo=float(result['saldo']) if result['saldo'] else 0.0,
                        tipo_usuario=str(result['tipo_usuario'])
                    )
                
                # Si no es ni cliente ni inversionista, crear usuario base
                else:
                    usuario = Usuario(
                        identificacion=str(result['identificacion']),
                        nombre=result['nombre'],
                        apellido=result['apellido'],
                        direccion=result['direccion'],
                        telefono1=result['telefono1'],
                        perfil=perfil
                    )
                
                self.logger.info(f"Usuario recuperado exitosamente: {usuario.nombre} {usuario.apellido}")
                return usuario
            
            self.logger.warning(f"No se encontró usuario con identificación: {identificacion}")
            return None
            
        except Error as e:
            self.logger.error(f"Error al obtener usuario: {str(e)}")
            LoggerManager.log_exception(LogCategory.USUARIOS, e, "Error en la recuperación de usuario")
            return None
            
        finally:
            if 'cursor' in locals():
                cursor.close()
            if 'connection' in locals() and connection.is_connected():
                connection.close()

    def update_user(self, usuario: Usuario, username: str, password: str) -> bool:
        """
        Actualiza la información de un usuario existente
        """
        try:
            connection = create_connection(username, password)
            if not connection:
                self.logger.error("No se pudo establecer conexión para actualizar usuario")
                return False

            cursor = connection.cursor()
            
            try:
                # Iniciar transacción
                connection.start_transaction()
                
                # Actualizar tabla usuario
                query_usuario = """
                    UPDATE usuario 
                    SET nombre = %s, apellido = %s, direccion = %s, telefono1 = %s
                    WHERE identificacion = %s
                """
                values_usuario = (
                    usuario.nombre,
                    usuario.apellido,
                    usuario.direccion,
                    usuario.telefono1,
                    usuario.identificacion
                )
                cursor.execute(query_usuario, values_usuario)
                
                # Si es un cliente, actualizar tabla cliente
                if isinstance(usuario, Cliente):
                    query_cliente = """
                        UPDATE cliente 
                        SET telefono2 = %s, origen = %s, correo = %s, empresa = %s
                        WHERE user_identificacion = %s
                    """
                    values_cliente = (
                        usuario.telefono2,
                        usuario.origen,
                        usuario.correo,
                        usuario.empresa,
                        usuario.identificacion
                    )
                    cursor.execute(query_cliente, values_cliente)
                
                # Si es un inversionista, actualizar tabla inversionista
                elif isinstance(usuario, Inversionista):
                    query_inversionista = """
                        UPDATE inversionista 
                        SET tipo_usuario = %s, user_name = %s, saldo = %s
                        WHERE user_identificacion = %s
                    """
                    values_inversionista = (
                        usuario.tipo_usuario,
                        usuario.user_name,
                        usuario.saldo,
                        usuario.identificacion
                    )
                    cursor.execute(query_inversionista, values_inversionista)
                
                # Confirmar transacción
                connection.commit()
                self.logger.info(f"Usuario actualizado exitosamente: {usuario.nombre} {usuario.apellido}")
                return True
                
            except Error as e:
                connection.rollback()
                self.logger.error(f"Error al actualizar usuario: {str(e)}")
                LoggerManager.log_exception(LogCategory.USUARIOS, e, "Error en la actualización de usuario")
                return False
                
            finally:
                cursor.close()
                connection.close()
                
        except Exception as e:
            self.logger.error(f"Error inesperado al actualizar usuario: {str(e)}")
            LoggerManager.log_exception(LogCategory.USUARIOS, e, "Error inesperado en la actualización de usuario")
            return False

    def buscar_usuarios(self, criterio: str, valor: str, username: str, password: str) -> list:
        """
        Busca usuarios según diferentes criterios
        """
        try:
            connection = create_connection(username, password)
            if not connection:
                self.logger.error("No se pudo establecer conexión para buscar usuarios")
                return []

            cursor = connection.cursor(dictionary=True)
            
            # Construir la consulta según el criterio
            query = """
                SELECT u.*, u.estado as estado_usuario, p.id_perfil, p.descrption as perfil_descripcion
                FROM usuario u
                JOIN usuarioperfil up ON u.identificacion = up.identificacion
                JOIN perfil p ON up.id_perfil = p.id_perfil
                WHERE 1=1
            """
            
            params = []
            if criterio == "identificacion":
                query += " AND u.identificacion = %s"
                params.append(valor)
            elif criterio == "nombre":
                query += " AND u.nombre LIKE %s"
                params.append(f"%{valor}%")
            elif criterio == "apellido":
                query += " AND u.apellido LIKE %s"
                params.append(f"%{valor}%")
            elif criterio == "perfil":
                query += " AND p.descrption LIKE %s"
                params.append(f"%{valor}%")
                
            query += " ORDER BY u.apellido, u.nombre"
            
            cursor.execute(query, params)
            results = cursor.fetchall()
            
            usuarios = []
            for result in results:
                perfil = Perfil(
                    id_perfil=result['id_perfil'],
                    description=result['perfil_descripcion']
                )
                
                usuario = Usuario(
                    identificacion=result['identificacion'],
                    nombre=result['nombre'],
                    apellido=result['apellido'],
                    direccion=result['direccion'],
                    telefono1=result['telefono1'],
                    perfil=perfil
                )
                usuarios.append(usuario)
            
            return usuarios
            
        except Error as e:
            self.logger.error(f"Error al buscar usuarios: {str(e)}")
            LoggerManager.log_exception(LogCategory.USUARIOS, e, "Error en la búsqueda de usuarios")
            return []
            
        finally:
            if 'cursor' in locals():
                cursor.close()
            if 'connection' in locals() and connection.is_connected():
                connection.close()

    def desactivar_usuario(self, identificacion: str, username: str, password: str) -> bool:
        """
        Desactiva un usuario en el sistema
        """
        try:
            connection = create_connection(username, password)
            if not connection:
                self.logger.error("No se pudo establecer conexión para desactivar usuario")
                return False

            cursor = connection.cursor()
            
            try:
                # Iniciar transacción
                connection.start_transaction()
                
                # Actualizar estado del usuario
                query = """
                    UPDATE usuario 
                    SET activo = 0 
                    WHERE identificacion = %s
                """
                cursor.execute(query, (identificacion,))
                
                # Confirmar transacción
                connection.commit()
                self.logger.info(f"Usuario desactivado exitosamente: {identificacion}")
                return True
                
            except Error as e:
                connection.rollback()
                self.logger.error(f"Error al desactivar usuario: {str(e)}")
                LoggerManager.log_exception(LogCategory.USUARIOS, e, "Error en la desactivación de usuario")
                return False
                
            finally:
                cursor.close()
                connection.close()
                
        except Exception as e:
            self.logger.error(f"Error inesperado al desactivar usuario: {str(e)}")
            LoggerManager.log_exception(LogCategory.USUARIOS, e, "Error inesperado en la desactivación de usuario")
            return False

    def list_users_by_profile(self, profile_id: int, username: str, password: str) -> list:
        """
        Lista todos los usuarios que tienen un perfil específico
        """
        try:
            connection = create_connection(username, password)
            if not connection:
                self.logger.error("No se pudo establecer conexión para listar usuarios")
                return []

            cursor = connection.cursor(dictionary=True)
            
            query = """
                SELECT u.*, p.id_perfil, p.descrption as perfil_descripcion
                FROM usuario u
                JOIN usuarioperfil up ON u.identificacion = up.identificacion
                JOIN perfil p ON up.id_perfil = p.id_perfil
                WHERE p.id_perfil = %s
                ORDER BY u.apellido, u.nombre
            """
            
            cursor.execute(query, (profile_id,))
            results = cursor.fetchall()
            
            usuarios = []
            for result in results:
                perfil = Perfil(
                    id_perfil=result['id_perfil'],
                    description=result['perfil_descripcion']
                )
                
                usuario = Usuario(
                    identificacion=str(result['identificacion']),
                    nombre=result['nombre'],
                    apellido=result['apellido'],
                    direccion=result['direccion'],
                    telefono1=result['telefono1'],
                    estado=result['estado'],  
                    perfil=perfil
                )
                usuarios.append(usuario)
            
            self.logger.info(f"Recuperados {len(usuarios)} usuarios con perfil {profile_id}")
            return usuarios
            
        except Error as e:
            self.logger.error(f"Error al listar usuarios: {str(e)}")
            LoggerManager.log_exception(LogCategory.USUARIOS, e, "Error en el listado de usuarios")
            return []
            
        finally:
            if 'cursor' in locals():
                cursor.close()
            if 'connection' in locals() and connection.is_connected():
                connection.close()

    def delete_user(self, identificacion: str, username: str, password: str) -> bool:
        """
        Elimina un usuario del sistema
        """
        try:
            connection = create_connection(username, password)
            if not connection:
                self.logger.error("No se pudo establecer conexión para eliminar usuario")
                return False

            cursor = connection.cursor()
            
            try:
                # Iniciar transacción
                connection.start_transaction()
                
                # Primero eliminar de las tablas dependientes
                # La eliminación en cascada manejará las demás tablas
                cursor.execute("DELETE FROM usuario WHERE identificacion = %s", (identificacion,))
                
                # Confirmar transacción
                connection.commit()
                self.logger.info(f"Usuario eliminado exitosamente: {identificacion}")
                return True
                
            except Error as e:
                connection.rollback()
                self.logger.error(f"Error al eliminar usuario: {str(e)}")
                LoggerManager.log_exception(LogCategory.USUARIOS, e, "Error en la eliminación de usuario")
                return False
                
            finally:
                cursor.close()
                connection.close()
                
        except Exception as e:
            self.logger.error(f"Error inesperado al eliminar usuario: {str(e)}")
            LoggerManager.log_exception(LogCategory.USUARIOS, e, "Error inesperado en la eliminación de usuario")
            return False
