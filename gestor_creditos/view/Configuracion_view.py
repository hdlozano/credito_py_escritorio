# filepath: d:\Desarrollos personal\python projects\Creditos\gestor_creditos\view\configuracion_view.py
import tkinter as tk
from tkinter import ttk  # Para usar widgets más modernos (opcional)
from gestor_creditos.view import constants

class ConfiguracionView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        # Configurar el estilo de la vista
        self.configure(bg=constants.COLOR_BACKGROUND)

        # Etiqueta de título
        titulo_label = tk.Label(self, text="Configuración", font=constants.FONT_TITLE, bg=constants.COLOR_BACKGROUND, fg=constants.COLOR_TEXT)
        titulo_label.pack(pady=20)

        # --- Aquí puedes agregar los widgets para la configuración ---
        # Ejemplo:
        # etiqueta_ejemplo = tk.Label(self, text="Opción 1:", font=constants.FONT_TEXT, bg=constants.COLOR_BACKGROUND, fg=constants.COLOR_TEXT)
        # etiqueta_ejemplo.pack(pady=5)
        # entrada_ejemplo = tk.Entry(self, width=constants.ENTRY_WIDTH)
        # entrada_ejemplo.pack(pady=5)

        # Botón de guardar (ejemplo)
        # guardar_button = tk.Button(self, text="Guardar", font=constants.FONT_BUTTON, command=self.guardar_configuracion)
        # guardar_button.pack(pady=20)

    def guardar_configuracion(self):
        """Función para guardar la configuración (ejemplo)."""
        # --- Aquí puedes agregar la lógica para guardar la configuración ---
        print("Configuración guardada")