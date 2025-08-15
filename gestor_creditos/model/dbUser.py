from mysql.connector import Error
from gestor_creditos.controller.database import DatabaseConnection
from gestor_creditos.model.user import Usuario, Cliente, Inversionista, Perfil
from gestor_creditos.model.logger_config import LoggerManager, LogCategory
from typing import Optional, List, Tuple, Dict, Union

class DbUser:
    """Clase para gestionar usuarios en la base de datos"""
    
    def __init__(self):
        self.logger = LoggerManager.get_logger(LogCategory.USUARIOS)
        self.db = DatabaseConnection.get_instance()

    def create_user(self, usuario: Usuario, userLogin: Usuario) -> Tuple[bool, str]:
        """
        Crea un nuevo usuario en la base de datos con su perfil correspondiente.
        
        Args:
            usuario: Usuario a crear
            usuarioLogin: usuario que esta logueado en el sistema
            
        Returns:
            Tuple[bool, str]: (éxito de la operación, mensaje descriptivo)
        """
        connection = None
        cursor = None
        try:
            # Crear nueva conexión usando las credenciales proporcionadas
            connection = self.db.create_connection(
                userLogin.perfil.username,
                userLogin.perfil.password
            )
            
            if not connection:
                return False, "No se pudo establecer conexión para crear usuario"

            cursor = connection.cursor()
            
            try:
                # Verificar si el usuario ya existe
                check_query = "SELECT identificacion FROM usuario WHERE identificacion = %s"
                cursor.execute(check_query, (usuario.identificacion,))
                if cursor.fetchone():
                    return False, f"Ya existe un usuario con la identificación {usuario.identificacion}"

                # Iniciar transacción
                self.db.begin_transaction(connection)
                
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
                values_perfil = (
                    usuario.identificacion,
                    usuario.perfil.id_perfil,
                    usuario.perfil.username
                )
                cursor.execute(query_perfil, values_perfil)
                
                # Si es un cliente, verificar e insertar en la tabla cliente
                if isinstance(usuario, Cliente):
                    # Verificar si ya existe en la tabla cliente
                    check_cliente = "SELECT user_identificacion FROM cliente WHERE user_identificacion = %s"
                    cursor.execute(check_cliente, (usuario.identificacion,))
                    if cursor.fetchone():
                        self.db.rollback_transaction(connection)
                        return False, f"Ya existe un cliente con la identificación {usuario.identificacion}"
                        
                    # Insertar en tabla cliente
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
                
                # Si es un inversionista, verificar e insertar en la tabla inversionista
                elif isinstance(usuario, Inversionista):
                    # Verificar si ya existe en la tabla inversionista
                    check_inversionista = "SELECT user_identificacion FROM inversionista WHERE user_identificacion = %s"
                    cursor.execute(check_inversionista, (usuario.identificacion,))
                    if cursor.fetchone():
                        self.db.rollback_transaction(connection)
                        return False, f"Ya existe un inversionista con la identificación {usuario.identificacion}"
                        
                    # Verificar si el nombre de usuario ya existe
                    check_username = "SELECT user_identificacion FROM inversionista WHERE user_name = %s"
                    cursor.execute(check_username, (usuario.user_name,))
                    if cursor.fetchone():
                        self.db.rollback_transaction(connection)
                        return False, f"El nombre de usuario {usuario.user_name} ya está en uso"
                        
                    # Insertar en tabla inversionista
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
                self.db.commit_transaction(connection)
                self.logger.info(f"Usuario creado exitosamente: {usuario.nombre} {usuario.apellido}")
                return True, "Usuario creado exitosamente"
                
            except Error as e:
                self.db.rollback_transaction(connection)
                error_msg = f"Error al crear usuario: {str(e)}"
                self.logger.error(error_msg)
                LoggerManager.log_exception(LogCategory.USUARIOS, e, "Error en la creación de usuario")
                return False, error_msg
                
            finally:
                if cursor:
                    cursor.close()
                
        except Exception as e:
            error_msg = f"Error inesperado al crear usuario: {str(e)}"
            self.logger.error(error_msg)
            LoggerManager.log_exception(LogCategory.USUARIOS, e, "Error inesperado en la creación de usuario")
            return False, error_msg
        finally:
            if connection:
                self.db.close_connection(connection)

    def get_user_by_id(self, identificacion: str, userLogin: Usuario) -> Tuple[Optional[Usuario], str]:
        """
        Obtiene un usuario por su identificación
        
        Args:
            identificacion: ID del usuario a buscar
            username: Nombre de usuario del administrador
            password: Contraseña del administrador
            
        Returns:
            Tuple[Optional[Usuario], str]: (Usuario encontrado o None, mensaje descriptivo)
        """
        connection = None
        cursor = None
        try:
            connection = self.db.create_connection(
                userLogin.perfil.username,
                userLogin.perfil.password
            )
            if not connection:
                return None, "No se pudo establecer conexión para obtener usuario"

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
                return usuario, "Usuario recuperado exitosamente"
            
            self.logger.warning(f"No se encontró usuario con identificación: {identificacion}")
            return None, "Usuario no encontrado"
            
        except Error as e:
            error_msg = f"Error al obtener usuario: {str(e)}"
            self.logger.error(error_msg)
            LoggerManager.log_exception(LogCategory.USUARIOS, e, "Error en la recuperación de usuario")
            return None, error_msg
            
        finally:
            if cursor:
                cursor.close()
            if connection:
                self.db.close_connection(connection)

    def update_user(self, usuario: Usuario, userLogin: Usuario) -> Tuple[bool, str]:
        """
        Actualiza la información de un usuario existente
        
        Args:
            usuario: Usuario con los datos actualizados
            userLogin: Usuario que está logueado en el sistema

        Returns:
            Tuple[bool, str]: (éxito de la operación, mensaje descriptivo)
        """
        connection = None
        cursor = None
        try:
            connection = self.db.create_connection(
                userLogin.perfil.username,
                userLogin.perfil.password
            )
            if not connection:
                return False, "No se pudo establecer conexión para actualizar usuario"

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
                self.db.commit_transaction(connection)
                self.logger.info(f"Usuario actualizado exitosamente: {usuario.nombre} {usuario.apellido}")
                return True, "Usuario actualizado exitosamente"
                
            except Error as e:
                self.db.rollback_transaction(connection)
                error_msg = f"Error al actualizar usuario: {str(e)}"
                self.logger.error(error_msg)
                LoggerManager.log_exception(LogCategory.USUARIOS, e, "Error en la actualización de usuario")
                return False, error_msg
                
            finally:
                if cursor:
                    cursor.close()
                
        except Exception as e:
            error_msg = f"Error inesperado al actualizar usuario: {str(e)}"
            self.logger.error(error_msg)
            LoggerManager.log_exception(LogCategory.USUARIOS, e, "Error inesperado en la actualización de usuario")
            return False, error_msg
        finally:
            if connection:
                self.db.close_connection(connection)

    def buscar_usuarios(self, criterio: str, valor: str, userLogin: Usuario) -> Tuple[List[Usuario], str]:
        """
        Busca usuarios según diferentes criterios
        
        Args:
            criterio: Campo por el cual buscar (identificacion, nombre, apellido, perfil)
            valor: Valor a buscar
            userLogin: Usuario que está logueado en el sistema

        Returns:
            Tuple[List[Usuario], str]: (Lista de usuarios encontrados, mensaje descriptivo)
        """
        connection = None
        cursor = None
        try:
            connection = self.db.create_connection(
                userLogin.perfil.username,
                userLogin.perfil.password
            )
            if not connection:
                return [], "No se pudo establecer conexión para buscar usuarios"

            cursor = connection.cursor(dictionary=True)
            
            # Construir la consulta según el criterio
            query = """
                SELECT u.*, u.estado as estado_usuario, p.id_perfil, p.description as perfil_descripcion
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
                query += " AND p.description LIKE %s"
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
                    perfil=perfil,
                    estado=result['estado_usuario']
                )
                usuarios.append(usuario)
            
            return usuarios, f"Se encontraron {len(usuarios)} usuarios"
            
        except Error as e:
            error_msg = f"Error al buscar usuarios: {str(e)}"
            self.logger.error(error_msg)
            LoggerManager.log_exception(LogCategory.USUARIOS, e, "Error en la búsqueda de usuarios")
            return [], error_msg
            
        finally:
            if cursor:
                cursor.close()
            if connection:
                self.db.close_connection(connection)

    def desactivar_usuario(self, identificacion: str, userLogin: Usuario) -> Tuple[bool, str]:
        """
        Desactiva un usuario en el sistema
        
        Args:
            identificacion: ID del usuario a desactivar
            userLogin: Usuario que está logueado en el sistema

        Returns:
            Tuple[bool, str]: (éxito de la operación, mensaje descriptivo)
        """
        connection = None
        cursor = None
        try:
            connection = self.db.create_connection(
                userLogin.perfil.username,
                userLogin.perfil.password
            )
            if not connection:
                return False, "No se pudo establecer conexión para desactivar usuario"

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
                self.db.commit_transaction(connection)
                self.logger.info(f"Usuario desactivado exitosamente: {identificacion}")
                return True, "Usuario desactivado exitosamente"
                
            except Error as e:
                self.db.rollback_transaction(connection)
                error_msg = f"Error al desactivar usuario: {str(e)}"
                self.logger.error(error_msg)
                LoggerManager.log_exception(LogCategory.USUARIOS, e, "Error en la desactivación de usuario")
                return False, error_msg
                
            finally:
                if cursor:
                    cursor.close()
                
        except Exception as e:
            error_msg = f"Error inesperado al desactivar usuario: {str(e)}"
            self.logger.error(error_msg)
            LoggerManager.log_exception(LogCategory.USUARIOS, e, "Error inesperado en la desactivación de usuario")
            return False, error_msg
        finally:
            if connection:
                self.db.close_connection(connection)

    def list_users_by_profile(self, profile_id: int, userLogin: Usuario) -> Tuple[List[Usuario], str]:
        """
        Lista todos los usuarios que tienen un perfil específico
        
        Args:
            profile_id: ID del perfil a buscar
            userLogin: Usuario que está logueado en el sistema

        Returns:
            Tuple[List[Usuario], str]: (Lista de usuarios encontrados, mensaje descriptivo)
        """
        connection = None
        cursor = None
        try:
            connection = self.db.create_connection(
                userLogin.perfil.username,
                userLogin.perfil.password
            )
            if not connection:
                return [], "No se pudo establecer conexión para listar usuarios"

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
                    estado=result['estado_usuario'],  
                    perfil=perfil
                )
                usuarios.append(usuario)
            
            msg = f"Recuperados {len(usuarios)} usuarios con perfil {profile_id}"
            self.logger.info(msg)
            return usuarios, msg
            
        except Error as e:
            error_msg = f"Error al listar usuarios: {str(e)}"
            self.logger.error(error_msg)
            LoggerManager.log_exception(LogCategory.USUARIOS, e, "Error en el listado de usuarios")
            return [], error_msg
            
        finally:
            if cursor:
                cursor.close()
            if connection:
                self.db.close_connection(connection)

    def delete_user(self, identificacion: str, userLogin: Usuario) -> Tuple[bool, str]:
        """
        Elimina un usuario del sistema
        
        Args:
            identificacion: ID del usuario a eliminar
            userLogin: Usuario que está logueado en el sistema
            
        Returns:
            Tuple[bool, str]: (éxito de la operación, mensaje descriptivo)
        """
        connection = None
        cursor = None
        try:
            connection = self.db.create_connection(
                userLogin.perfil.username,
                userLogin.perfil.password
            )
            if not connection:
                return False, "No se pudo establecer conexión para eliminar usuario"

            cursor = connection.cursor()
            
            try:
                # Iniciar transacción
                self.db.begin_transaction(connection)
                
                # Primero eliminar de las tablas dependientes
                # La eliminación en cascada manejará las demás tablas
                cursor.execute("DELETE FROM usuario WHERE identificacion = %s", (identificacion,))
                
                # Confirmar transacción
                self.db.commit_transaction(connection)
                self.logger.info(f"Usuario eliminado exitosamente: {identificacion}")
                return True, "Usuario eliminado exitosamente"
                
            except Error as e:
                self.db.rollback_transaction(connection)
                error_msg = f"Error al eliminar usuario: {str(e)}"
                self.logger.error(error_msg)
                LoggerManager.log_exception(LogCategory.USUARIOS, e, "Error en la eliminación de usuario")
                return False, error_msg
                
            finally:
                if cursor:
                    cursor.close()
                
        except Exception as e:
            error_msg = f"Error inesperado al eliminar usuario: {str(e)}"
            self.logger.error(error_msg)
            LoggerManager.log_exception(LogCategory.USUARIOS, e, "Error inesperado en la eliminación de usuario")
            return False, error_msg
        finally:
            if connection:
                self.db.close_connection(connection)
