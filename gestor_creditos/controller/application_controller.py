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
        """
        if not self.usuariologin or not hasattr(self.usuariologin, 'username'):
            return False, "No hay usuario logueado o no tiene permisos"
        return self.user_db.create_user(datos_usuario, self.usuariologin.perfil.username, self.usuariologin.perfil.password)
    
    def consultar_usuarios(self, filtros=None):
        """
        Maneja la consulta de usuarios con filtros opcionales usando las credenciales del usuario logueado
        """
        if not self.usuariologin or not hasattr(self.usuariologin.perfil, 'username'):
            return False, "No hay usuario logueado o no tiene permisos"
        return self.user_db.buscar_usuarios(filtros, self.usuariologin.perfil.username, self.usuariologin.perfil.password)
    
    def desactivar_usuario(self, id_usuario):
        """
        Maneja la desactivación de un usuario usando las credenciales del usuario logueado
        """
        if not self.usuariologin or not hasattr(self.usuariologin.perfil, 'username'):
            return False, "No hay usuario logueado o no tiene permisos"
        return self.user_db.desactivar_usuario(id_usuario, self.usuariologin.perfil.username, self.usuariologin.perfil.password)
    
    def activar_usuario(self, id_usuario):
        """
        Maneja la activación de un usuario usando las credenciales del usuario logueado
        """
        if not self.usuariologin or not hasattr(self.usuariologin.perfil, 'username'):
            return False, "No hay usuario logueado o no tiene permisos"
        return self.user_db.activar_usuario(id_usuario, self.usuariologin.perfil.username, self.usuariologin.perfil.password)
    
    def obtener_perfiles(self):
        """
        Obtiene la lista de perfiles disponibles usando las credenciales del usuario logueado
        """
        if not self.usuariologin or not hasattr(self.usuariologin.perfil, 'username'):
            return False, "No hay usuario logueado o no tiene permisos"
        return self.user_db.obtener_perfiles(self.usuariologin.perfil.username, self.usuariologin.perfil.password)
