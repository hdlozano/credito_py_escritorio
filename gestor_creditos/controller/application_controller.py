import tkinter as tk
from model import database
from model.loginDb import LoginDb
from model.dbUser import DbUser

class ApplicationController:
    def __init__(self):
        self.login_db = LoginDb()  # Crear una instancia de LoginDb
        self.user_db = DbUser()    # Crear una instancia de DbUser
        self.usuariologin = None   # Variable para almacenar el usuario logueado

    def login(self, usuario, contrasena):
        """
        Maneja el proceso de login utilizando LoginDb
        """
        resultado = self.login_db.login_user(usuario, contrasena)
        if resultado['success']:
            self.usuariologin = resultado['usuario']
        return resultado
    
    def crear_usuario(self, datos_usuario):
        """
        Maneja la creación de un nuevo usuario usando las credenciales del usuario logueado
        
        Args:
            datos_usuario: Usuario a crear
            
        Returns:
            Tuple[bool, str]: (éxito de la operación, mensaje descriptivo)
        """
        if not self.usuariologin:
            return False, "No hay usuario logueado"
        if not hasattr(self.usuariologin.perfil, 'username'):
            return False, "El usuario logueado no tiene permisos suficientes"
        return self.user_db.create_user(datos_usuario, self.usuariologin)
    
    def buscar_usuarios(self, criterio: str, valor: str):
        """
        Maneja la consulta de usuarios según criterios usando las credenciales del usuario logueado
        
        Args:
            criterio: Campo por el cual buscar
            valor: Valor a buscar
            
        Returns:
            Tuple[List[Usuario], str]: (Lista de usuarios encontrados, mensaje descriptivo)
        """
        if not self.usuariologin:
            return [], "No hay usuario logueado"
        if not hasattr(self.usuariologin.perfil, 'username'):
            return [], "El usuario logueado no tiene permisos suficientes"
        return self.user_db.buscar_usuarios(criterio, valor, self.usuariologin)
    
    def desactivar_usuario(self, id_usuario):
        """
        Maneja la desactivación de un usuario usando las credenciales del usuario logueado
        
        Args:
            id_usuario: ID del usuario a desactivar
            
        Returns:
            Tuple[bool, str]: (éxito de la operación, mensaje descriptivo)
        """
        if not self.usuariologin:
            return False, "No hay usuario logueado"
        if not hasattr(self.usuariologin.perfil, 'username'):
            return False, "El usuario logueado no tiene permisos suficientes"
        return self.user_db.desactivar_usuario(id_usuario, self.usuariologin)
    
    def get_user_by_id(self, id_usuario):
        """
        Obtiene un usuario por su ID usando las credenciales del usuario logueado
        
        Args:
            id_usuario: ID del usuario a buscar
            
        Returns:
            Tuple[Optional[Usuario], str]: (Usuario encontrado o None, mensaje descriptivo)
        """
        if not self.usuariologin:
            return None, "No hay usuario logueado"
        if not hasattr(self.usuariologin.perfil, 'username'):
            return None, "El usuario logueado no tiene permisos suficientes"
        return self.user_db.get_user_by_id(id_usuario, self.usuariologin)
    
    def list_users_by_profile(self, profile_id: int):
        """
        Lista usuarios por perfil usando las credenciales del usuario logueado
        
        Args:
            profile_id: ID del perfil a buscar
            
        Returns:
            Tuple[List[Usuario], str]: (Lista de usuarios encontrados, mensaje descriptivo)
        """
        if not self.usuariologin:
            return [], "No hay usuario logueado"
        if not hasattr(self.usuariologin.perfil, 'username'):
            return [], "El usuario logueado no tiene permisos suficientes"
        return self.user_db.list_users_by_profile(profile_id, self.usuariologin)
