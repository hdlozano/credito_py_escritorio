# En el archivo: gestor_creditos/view/form_loguin.py

import tkinter as tk
import os
from tkinter import ttk, messagebox
from . import generic as utl 
from PIL import Image, ImageTk
from gestor_creditos.controller.application_controller import ApplicationController as ctl
from gestor_creditos.view.form_master import MasterPanell
import gestor_creditos.view.constants as constant

class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Gestor de Créditos")
        self.root.geometry(f"{constant.LOGIN_WIDTH}x{constant.LOGIN_HEIGHT}")
        self.root.config(bg=constant.COLOR_BACKGROUND)
        self.root.resizable(width=0, height=0)
        utl.centrar_ventana(self.root, constant.LOGIN_WIDTH, constant.LOGIN_HEIGHT)
        
        self.controller = ctl()  # Crear una instancia del controlador
        self.create_widgets()
        self.root.mainloop()

    def create_widgets(self):
        # --- Panel Izquierdo (Logo) ---
        frame_logo = tk.Frame(
            self.root,
            bd=constant.BORDER_WIDTH,
            relief=constant.RELIEF_STYLE,
            bg=constant.COLOR_BACKGROUND,
            highlightbackground=constant.COLOR_PRIMARY,
            highlightthickness=constant.BORDER_WIDTH
        )
        frame_logo.pack(side="left", expand=tk.NO, fill=tk.BOTH)
        
        # --- Lógica para cargar y redimensionar la imagen ---
        ancho_objetivo = 300
        
        script_dir = os.path.dirname(os.path.abspath(__file__))
        ruta_imagen = os.path.join(script_dir, "..", "assets", "logo", "logo.png")

        try:
            imagen_original = utl.leer_imagen_pillow(ruta_imagen)
            
            ancho_original, alto_original = imagen_original.size
            ratio = ancho_original / alto_original
            alto_objetivo = int(ancho_objetivo / ratio)
            
            imagen_redimensionada = imagen_original.resize((ancho_objetivo, alto_objetivo), Image.LANCZOS)
            self.logo = ImageTk.PhotoImage(imagen_redimensionada)
            
            label_logo = tk.Label(frame_logo, image=self.logo, bg=constant.COLOR_BACKGROUND)
            label_logo.pack(expand=True, pady=constant.PAD_LARGE)
            
        except FileNotFoundError:
            messagebox.showerror("Error", f"No se encontró la imagen en la ruta:\n{ruta_imagen}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar la imagen: {e}")

        # --- Panel Derecho (Formulario) ---
        frame_form = tk.Frame(
            self.root,
            bd=0,
            relief=constant.RELIEF_STYLE,
            bg=constant.COLOR_BACKGROUND
        )
        frame_form.pack(side="right", expand=tk.YES, fill=tk.BOTH)
        
        # Frame interno para centrar el contenido
        frame_form_top = tk.Frame(
            frame_form,
            bd=0,
            relief=constant.RELIEF_STYLE,
            bg=constant.COLOR_BACKGROUND
        )
        frame_form_top.pack(expand=tk.YES)

        # Etiqueta y entrada de usuario
        self.etiqueta_usuario = tk.Label(
            frame_form_top,
            text="Usuario:",
            bg=constant.COLOR_BACKGROUND,
            fg=constant.COLOR_TEXT,
            font=constant.FONT_LABEL
        )
        self.etiqueta_usuario.pack(pady=constant.PAD_MEDIUM)
        
        self.entrada_usuario = tk.Entry(
            frame_form_top,
            font=constant.FONT_ENTRY,
            width=constant.ENTRY_WIDTH
        )
        self.entrada_usuario.pack(pady=constant.PAD_SMALL, padx=constant.PAD_LARGE, fill=tk.X)
        
        # Etiqueta y entrada de contraseña
        self.etiqueta_contrasena = tk.Label(
            frame_form_top,
            text="Contraseña:",
            bg=constant.COLOR_BACKGROUND,
            fg=constant.COLOR_TEXT,
            font=constant.FONT_LABEL
        )
        self.etiqueta_contrasena.pack(pady=constant.PAD_MEDIUM)
        
        self.contrasena = tk.Entry(
            frame_form_top,
            show="*",
            font=constant.FONT_ENTRY,
            width=constant.ENTRY_WIDTH
        )
        self.contrasena.pack(pady=constant.PAD_SMALL, padx=constant.PAD_LARGE, fill=tk.X)

        # Botón de Login
        login_button = tk.Button(
            frame_form_top,
            text="Login",
            font=constant.FONT_BUTTON,
            bg=constant.COLOR_PRIMARY,
            fg=constant.COLOR_BUTTON_TEXT,
            relief=tk.FLAT,
            cursor="hand2",
            command=self.loguin,
            width=constant.BUTTON_WIDTH,
            height=constant.BUTTON_HEIGHT
        )
        login_button.pack(pady=constant.PAD_LARGE)
        
        # Botón de Prueba
        prueba_buton = tk.Button(
            frame_form_top,
            text="Prueba",
            font=constant.FONT_BUTTON,
            bg=constant.COLOR_PRIMARY,
            fg=constant.COLOR_BUTTON_TEXT,
            relief=tk.FLAT,
            cursor="hand2",
            width=constant.BUTTON_WIDTH,
            height=constant.BUTTON_HEIGHT
        )
        prueba_buton.pack(pady=constant.PAD_LARGE)

    def loguin(self):
        usuario = self.entrada_usuario.get()
        contrasena = self.contrasena.get()
        
        # Usar la instancia del controlador para hacer login
        user = self.controller.login(usuario, contrasena)
        
        if user['success']:
            #messagebox.showinfo("Éxito", "Login exitoso")
            self.root.destroy()  # Cerrar ventana de login
            # Aquí puedes abrir la ventana principal
            master_panel = MasterPanell(user['usuario'], self.controller)
            
        else:
            messagebox.showerror("Error", user['message'])

    def salir(self):
        self.root.destroy()

