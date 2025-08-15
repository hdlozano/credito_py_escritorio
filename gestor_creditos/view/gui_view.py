# gestor_creditos/view/gui_view.py
import tkinter as tk
from tkinter import Menu, Label
from gestor_creditos.view import constants
from gestor_creditos.view.Configuracion_view import ConfiguracionView  # Importar ConfiguracionView

class MainView:
    """
    Define la ventana principal de la aplicación que aparece
    después de un inicio de sesión exitoso.
    """
    def __init__(self, parent, controller):
        self.parent = parent
        self.controller = controller

        # Configura la ventana principal (que es el 'parent' o 'root')
        self.parent.title("Gestor de Créditos - Principal")
        self.parent.geometry(f"{constants.WINDOW_WIDTH}x{constants.WINDOW_HEIGHT}") # Dale un tamaño generoso

        # Crear el menú
        self.menu_bar = Menu(self.parent)

        # Crear los comandos del menú directamente en la barra de menú
        self.menu_bar.add_command(label="Registro", command=self.open_registro_window)
        self.menu_bar.add_command(label="Calculadora", command=self.open_calculadora_window)
        self.menu_bar.add_command(label="Crédito", command=self.open_credito_window)
        self.menu_bar.add_command(label="Inversión", command=self.open_inversion_window)
        self.menu_bar.add_command(label="Recaudo", command=self.open_recaudo_window)
        self.menu_bar.add_command(label="Créditos sin Asignar", command=self.open_creditos_sin_asignar_window)
        self.menu_bar.add_command(label="Reportes", command=self.open_reportes_window)
        self.menu_bar.add_command(label="Análisis", command=self.open_analisis_window)
        self.menu_bar.add_command(label="Refinanciación", command=self.open_refinanciacion_window)
        self.menu_bar.add_command(label="Reasignar", command=self.open_reasignar_window)
        self.menu_bar.add_command(label="Configuración", command=self.open_configuracion_window)
        self.menu_bar.add_command(label="Salir", command=self.parent.quit)

        # Configurar la barra de menú en la ventana principal
        self.parent.config(menu=self.menu_bar)

        # Área para mostrar el contenido de cada opción
        self.content_area = tk.Frame(self.parent)
        self.content_area.pack(fill="both", expand=True)

        # Diccionario para almacenar las vistas
        self.views = {}

    # Métodos para abrir las "ventanas" correspondientes en el content_area
    def open_registro_window(self):
        self.show_content("Registro")

    def open_calculadora_window(self):
        self.show_content("Calculadora")

    def open_credito_window(self):
        self.show_content("Crédito")

    def open_inversion_window(self):
        self.show_content("Inversión")

    def open_recaudo_window(self):
        self.show_content("Recaudo")

    def open_creditos_sin_asignar_window(self):
        self.show_content("Créditos sin Asignar")

    def open_reportes_window(self):
        self.show_content("Reportes")

    def open_analisis_window(self):
        self.show_content("Análisis")

    def open_refinanciacion_window(self):
        self.show_content("Refinanciación")

    def open_reasignar_window(self):
        self.show_content("Reasignar")

    """ def open_configuracion_window(self):
        self.show_content("Configuración") """

    def show_content(self, view_name):
        # Ocultar todas las vistas
        for name, view in self.views.items():
            view.pack_forget()

        # Si la vista no existe, crearla
        if view_name not in self.views:
            view = self.create_view(view_name)
            self.views[view_name] = view

        # Mostrar la vista seleccionada
        self.views[view_name].pack(fill="both", expand=True)

    def create_view(self, view_name):
        # Crear un frame para la vista
        #view = tk.Frame(self.content_area)

        # Agregar un label con el nombre de la vista
        #label = Label(view, text=f"Contenido de {view_name}", font=("Arial", 20))
        #label.pack(pady=50)

        #return view
        if view_name == "Configuración":
            view = ConfiguracionView(self.content_area, self.controller)
        else:
            # Crear un frame para la vista
            view = tk.Frame(self.content_area)

            # Agregar un label con el nombre de la vista
            label = Label(view, text=f"Contenido de {view_name}", font=constants.FONT_TITLE) # Aplica la fuente del título al label
            label.pack(pady=50)

        return view

    def open_configuracion_window(self):
        # Ocultar todas las vistas
        print("Abriendo Configuración")
        
        for name, view in self.views.items():
            view.pack_forget()

        # Si la vista de configuración no existe, crearla
        if "Configuración" not in self.views:
            config_view = ConfiguracionView(self.content_area, self.controller)
            self.views["Configuración"] = config_view
        else:
            config_view = self.views["Configuración"]

        # Mostrar la vista de configuración
        config_view.pack(fill="both", expand=True)