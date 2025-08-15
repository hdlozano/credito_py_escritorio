import tkinter as tk
from tkinter.font import BOLD
import gestor_creditos.view.generic as utl
from tkinter import ttk, messagebox
from . import constants as const
from gestor_creditos.model.user import Usuario, Perfil
from gestor_creditos.controller.application_controller import ApplicationController as ctl

class MasterPanell:

    def __init__(self, usuario: Usuario, controller: ctl):
        self.root = tk.Tk()
        self.root.title("Gestor de Créditos")
        self.root.geometry(f"{const.WINDOW_WIDTH}x{const.WINDOW_HEIGHT}")
        self.root.config(bg=const.COLOR_BACKGROUND)
        utl.centrar_ventana(self.root, const.WINDOW_WIDTH, const.WINDOW_HEIGHT)
        
        # Guardar referencia al usuario y controlador
        self.usuario = usuario
        self.controller = controller
        
        # Configurar el diseño principal (esto también crea el menú)
        self.setup_main_layout()
        
        # Área de contenido principal
        self.content_frame = tk.Frame(
            self.root,
            bg=const.COLOR_BACKGROUND,
            padx=const.PAD_LARGE,
            pady=const.PAD_LARGE
        )
        self.content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Mostrar información del usuario
        self.show_user_info()
        
        self.root.mainloop()

    def setup_main_layout(self):
        """Configura la distribución principal de la ventana"""
        # Frame para la barra superior
        self.barra_superior = tk.Frame(self.root, bg=const.COLOR_PRIMARY, height=50)
        self.barra_superior.pack(fill=tk.X)
                # Configurar los menús según el rol
        if self.usuario.perfil.id_perfil == 1:  # Superusuario
            self.create_superuser_menu()
        elif self.usuario.perfil.id_perfil == 2:  # Administrador
            self.create_admin_menu()
        elif self.usuario.perfil.id_perfil == 3:  # Analista
            self.create_analyst_menu()
        elif self.usuario.perfil.id_perfil == 4:  # Cajero
            self.create_cashier_menu()
        elif self.usuario.perfil.id_perfil == 5:  # Inversionista
            self.create_investor_menu()
        
        # Información del usuario (a la derecha)
        user_label = tk.Label(
            self.barra_superior,
            text=f"{self.usuario.nombre.title()} {self.usuario.apellido.title()} - {self.usuario.perfil.description}",
            bg=const.COLOR_PRIMARY,
            fg="white",
            font=("Arial", 10, "bold")
        )
        user_label.pack(side=tk.RIGHT, padx=10)
        user_label.bind("<Button-1>", lambda e: self.show_user_menu(e))

    def show_user_menu(self, event):
        """Muestra el menú del usuario al hacer clic en su nombre"""
        user_menu = tk.Menu(self.root, tearoff=0)
        user_menu.add_command(label="Ver Perfil", command=self.show_user_profile)
        user_menu.add_separator()
        user_menu.add_command(label="Cerrar Sesión", command=self.logout)
        user_menu.post(event.x_root, event.y_root)

    def create_menu_button(self, text, menu_items):
        """Crea un botón de menú con sus submenús"""
        btn = tk.Menubutton(
            self.barra_superior,
            text=text,
            relief=tk.FLAT,
            bg=const.COLOR_PRIMARY,
            fg=const.COLOR_BUTTON_TEXT,
            font=const.FONT_TEXT
        )
        btn.pack(side=tk.LEFT, padx=const.PAD_SMALL)
        
        menu = tk.Menu(btn, tearoff=0)
        btn.config(menu=menu)
        
        for item in menu_items:
            if isinstance(item, dict):
                if 'items' in item:
                    # Si es un submenú con ítems
                    submenu = tk.Menu(menu, tearoff=0)
                    for subitem in item['items']:
                        if subitem == '-':
                            submenu.add_separator()
                        else:
                            submenu.add_command(
                                label=subitem['label'],
                                command=subitem['command']
                            )
                    menu.add_cascade(label=item['label'], menu=submenu)
                else:
                    # Si es un ítem directo
                    menu.add_command(label=item['label'], command=item['command'])
            elif item == '-':
                menu.add_separator()
            else:
                menu.add_command(label=item['label'], command=item['command'])
        
        return btn

    def create_superuser_menu(self):
        """Crea el menú para el superusuario"""
        # Menú Usuario
        usuario_items = [
            {'label': 'Nuevo Usuario', 'command': self.show_users},
            {'label': 'Consulta', 'command': self.consulta_usuarios},
            {'label': 'Desactivación', 'command': self.desactivar_usuario}
        ]
        self.create_menu_button("Usuario", usuario_items)

        # Botón Calculadora
        calculadora_btn = tk.Button(
            self.barra_superior,
            text="Calculadora",
            command=self.show_calculator,
            relief=tk.FLAT,
            bg=const.COLOR_PRIMARY,
            fg=const.COLOR_BUTTON_TEXT,
            font=const.FONT_TEXT,
            cursor="hand2"
        )
        calculadora_btn.pack(side=tk.LEFT, padx=const.PAD_SMALL)

        # Menú Crédito
        credito_items = [
            {'label': 'Nuevo Crédito', 'command': self.new_credit},
            {'label': 'Consulta', 'command': self.consulta_credito},
            {'label': 'Asignación', 'command': self.asignacion_credito},
            {'label': 'Modificación', 'command': self.modificacion_credito},
            {'label': 'Refinanciación', 'command': self.refinanciacion_credito},
            {'label': 'Reasignación', 'command': self.reasignacion_credito}
        ]
        self.create_menu_button("Crédito", credito_items)

        # Menú Inversión
        inversion_items = [
            {'label': 'Nueva Inversión', 'command': self.new_investment},
            {'label': 'Consulta', 'command': self.consulta_inversion},
            {'label': 'Estados', 'command': self.estados_inversion}
        ]
        self.create_menu_button("Inversión", inversion_items)

        # Menú Recaudo
        recaudo_items = [
            {'label': 'Cuota', 'command': self.recaudo_cuota},
            {'label': 'Abonos', 'command': self.recaudo_abonos},
            {'label': 'Cancelación', 'command': self.recaudo_cancelacion}
        ]
        self.create_menu_button("Recaudo", recaudo_items)

        # Menú Reportes
        reportes_items = [
            {'label': 'Estado de Cartera', 'command': self.show_portfolio_status},
            {'label': 'Reporte de Créditos', 'command': self.show_credits_report},
            {'label': 'Reporte de Inversiones', 'command': self.show_investments_report},
            {'label': 'Reporte de Recaudos', 'command': self.show_collection_report},
            {'label': 'Reporte de Morosidad', 'command': self.show_delinquency_report}
        ]
        self.create_menu_button("Reportes", reportes_items)

        # Menús adicionales
        self.create_menu_button("Análisis", [{'label': 'Análisis', 'command': self.show_analysis}])
        self.create_menu_button("Configuración", [{'label': 'Configuración', 'command': self.show_config}])
        
        # Botón Salida Segura
        salida_btn = tk.Button(
            self.barra_superior,
            text="Salida Segura",
            command=self.logout,
            relief=tk.FLAT,
            bg=const.COLOR_PRIMARY,
            fg=const.COLOR_BUTTON_TEXT,
            font=const.FONT_TEXT,
            cursor="hand2"
        )
        salida_btn.pack(side=tk.LEFT, padx=const.PAD_SMALL)

    def create_admin_menu(self):
        """Crea el menú para el administrador (similar al superusuario pero con restricciones)"""
        # Implementar igual que superusuario pero con restricciones específicas
        self.create_superuser_menu()  # Por ahora igual, luego ajustar permisos

    def create_analyst_menu(self):
        """Crea el menú para el analista"""
        # Menú Usuario
        usuario_items = [
            {
                'label': 'Usuario',
                'items': [
                    {'label': 'Nuevo Usuario', 'command': self.show_users},
                    {'label': 'Consulta', 'command': self.consulta_usuarios},
                    {'label': 'Desactivación', 'command': self.desactivar_usuario}
                ]
            }
        ]
        self.create_menu_button("Usuario", usuario_items)

        # Calculadora
        self.create_menu_button("Calculadora", [{'label': 'Calculadora', 'command': self.show_calculator}])

        # Menú Crédito
        credito_items = [
            {
                'label': 'Crédito',
                'items': [
                    {'label': 'Nuevo Crédito', 'command': self.new_credit},
                    {'label': 'Consulta', 'command': self.consulta_credito},
                    {'label': 'Asignación', 'command': self.asignacion_credito}
                ]
            }
        ]
        self.create_menu_button("Crédito", credito_items)

        # Menú Reportes
        reportes_items = [
            {
                'label': 'Reportes',
                'items': [
                    {'label': 'Estado de Cartera', 'command': self.show_portfolio_status},
                    {'label': 'Reporte de Créditos', 'command': self.show_credits_report}
                ]
            }
        ]
        self.create_menu_button("Reportes", reportes_items)

        # Menús adicionales
        self.create_menu_button("Análisis", [{'label': 'Análisis', 'command': self.show_analysis}])
        self.create_menu_button("Salida Segura", [{'label': 'Salir', 'command': self.logout}])

    def create_cashier_menu(self):
        """Crea el menú para el cajero"""
        # Menú Recaudo
        recaudo_items = [
            {
                'label': 'Recaudo',
                'items': [
                    {'label': 'Cuota', 'command': self.recaudo_cuota},
                    {'label': 'Abonos', 'command': self.recaudo_abonos},
                    {'label': 'Cancelación', 'command': self.recaudo_cancelacion}
                ]
            }
        ]
        self.create_menu_button("Recaudo", recaudo_items)
        self.create_menu_button("Salida Segura", [{'label': 'Salir', 'command': self.logout}])

    def create_investor_menu(self):
        """Crea el menú para el inversionista"""
        # Menú Crédito
        credito_items = [
            {
                'label': 'Crédito',
                'items': [
                    {'label': 'Consulta', 'command': self.consulta_credito}
                ]
            }
        ]
        self.create_menu_button("Crédito", credito_items)

        # Menú Reportes
        reportes_items = [
            {
                'label': 'Reportes',
                'items': [
                    {'label': 'Estado de Inversiones', 'command': self.show_investments_report},
                    {'label': 'Rendimientos', 'command': self.show_returns_report}
                ]
            }
        ]
        self.create_menu_button("Reportes", reportes_items)
        self.create_menu_button("Salida Segura", [{'label': 'Salir', 'command': self.logout}])

    def create_admin_menu(self, menu_bar):
        """Crea el menú para el administrador"""
        # Menú de Administración
        admin_menu = tk.Menu(menu_bar, tearoff=0)
        
        # Submenú de Usuarios
        usuarios_menu = tk.Menu(admin_menu, tearoff=0)
        usuarios_menu.add_command(label="Registrar Usuario", command=self.show_users)
        usuarios_menu.add_command(label="Administrar Usuarios", command=self.manage_users)
        admin_menu.add_cascade(label="Usuarios", menu=usuarios_menu)
        
        # Submenú de Créditos
        creditos_menu = tk.Menu(admin_menu, tearoff=0)
        creditos_menu.add_command(label="Nuevo Crédito", command=self.new_credit)
        creditos_menu.add_command(label="Administrar Créditos", command=self.manage_credits)
        admin_menu.add_cascade(label="Créditos", menu=creditos_menu)
        
        # Submenú de Inversiones
        inversiones_menu = tk.Menu(admin_menu, tearoff=0)
        inversiones_menu.add_command(label="Nueva Inversión", command=self.new_investment)
        inversiones_menu.add_command(label="Administrar Inversiones", command=self.manage_investments)
        admin_menu.add_cascade(label="Inversiones", menu=inversiones_menu)

        # Submenú de Reportes
        reportes_menu = tk.Menu(admin_menu, tearoff=0)
        reportes_menu.add_command(label="Estado de Cartera", command=self.show_portfolio_status)
        reportes_menu.add_command(label="Reporte de Créditos", command=self.show_credits_report)
        reportes_menu.add_command(label="Reporte de Inversiones", command=self.show_investments_report)
        admin_menu.add_cascade(label="Reportes", menu=reportes_menu)
        
        # Agregar el menú Admin a la barra
        menu_bar.add_cascade(label="Admin", menu=admin_menu)

    def create_investor_menu(self, menu_bar):
        """Crea el menú para el inversionista"""
        investor_menu = tk.Menu(menu_bar, tearoff=0)
        investor_menu.add_command(label="Mis Inversiones", command=self.show_my_investments)
        investor_menu.add_command(label="Oportunidades", command=self.show_opportunities)
        investor_menu.add_separator()
        investor_menu.add_command(label="Cerrar sesión", command=self.logout)
        menu_bar.add_cascade(label="Inversionista", menu=investor_menu)

    def create_client_menu(self, menu_bar):
        """Crea el menú para el cliente"""
        client_menu = tk.Menu(menu_bar, tearoff=0)
        client_menu.add_command(label="Mis Créditos", command=self.show_my_credits)
        client_menu.add_command(label="Solicitar Crédito", command=self.request_credit)
        client_menu.add_separator()
        client_menu.add_command(label="Cerrar sesión", command=self.logout)
        menu_bar.add_cascade(label="Cliente", menu=client_menu)

    def create_common_menu(self, menu_bar):
        """Crea el menú común para todos los usuarios"""
        common_menu = tk.Menu(menu_bar, tearoff=0)
        common_menu.add_command(label="Ayuda", command=self.show_help)
        common_menu.add_command(label="Acerca de", command=self.show_about)
        menu_bar.add_cascade(label="Archivo", menu=common_menu)

    def show_user_info(self):
        """Muestra información del usuario en el área de contenido"""
        info_label = tk.Label(
            self.content_frame,
            text=f"Bienvenido, {self.usuario.nombre.title()} {self.usuario.apellido.title()}",
            font=const.FONT_HEADER,
            bg=const.COLOR_BACKGROUND
        )
        info_label.pack(pady=const.PAD_SMALL)

    def show_users(self):
        """Muestra el formulario de registro de nuevo usuario"""
        from .gui_user import RegistroForm
        
        self.clear_content()
        
        # Crear el frame para el formulario con estilos consistentes
        form_frame = ttk.Frame(
            self.content_frame,
            padding=const.PAD_MEDIUM
        )
        form_frame.pack(
            fill=tk.BOTH,
            expand=True,
            padx=const.PAD_LARGE,
            pady=const.PAD_LARGE
        )
        
        # Crear el formulario de registro en modo nuevo
        RegistroForm(form_frame, self.usuario, self.controller, "nuevo")

    def show_investments(self):
        """Muestra el resumen de inversiones (solo para administradores)"""
        self.clear_content()
        # Aquí iría el código para mostrar el resumen de inversiones
        label = tk.Label(self.content_frame, text="Resumen de Inversiones", font=const.FONT_HEADER, bg=const.COLOR_BACKGROUND)
        label.pack(pady=const.PAD_SMALL)

    def show_my_investments(self):
        """Muestra las inversiones del usuario (inversionistas)"""
        self.clear_content()
        label = tk.Label(self.content_frame, text="Mis Inversiones", font=const.FONT_HEADER, bg=const.COLOR_BACKGROUND)
        label.pack(pady=const.PAD_SMALL)

    def show_opportunities(self):
        """Muestra las oportunidades de inversión"""
        self.clear_content()
        label = tk.Label(self.content_frame, text="Oportunidades de Inversión", font=const.FONT_HEADER, bg=const.COLOR_BACKGROUND)
        label.pack(pady=const.PAD_SMALL)

    def show_my_credits(self):
        """Muestra los créditos del cliente"""
        self.clear_content()
        label = tk.Label(self.content_frame, text="Mis Créditos", font=const.FONT_HEADER, bg=const.COLOR_BACKGROUND)
        label.pack(pady=const.PAD_SMALL)

    def request_credit(self):
        """Muestra el formulario para solicitar un crédito"""
        self.clear_content()
        label = tk.Label(self.content_frame, text="Solicitar Crédito", font=const.FONT_HEADER, bg=const.COLOR_BACKGROUND)
        label.pack(pady=const.PAD_SMALL)

    def show_help(self):
        """Muestra la ayuda del sistema"""
        messagebox.showinfo("Ayuda", "Sistema de Gestión de Créditos\n\nPara más información, contacte al administrador del sistema.")

    def show_about(self):
        """Muestra información sobre el sistema"""
        messagebox.showinfo("Acerca de", "Gestor de Créditos v1.0\n\nDesarrollado por HDLozano")

    def clear_content(self):
        """Limpia el área de contenido"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def show_user_profile(self):
        """Muestra el perfil del usuario actual"""
        self.clear_content()
        # Frame para la información del perfil
        profile_frame = ttk.LabelFrame(
            self.content_frame,
            text="Perfil de Usuario",
            padding=20
        )
        profile_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Información básica
        ttk.Label(
            profile_frame,
            text="Información Personal",
            font=const.FONT_HEADER
        ).pack(anchor=tk.W, pady=(0, 10))

        # Detalles del usuario
        details = [
            ("Identificación:", self.usuario.identificacion),
            ("Nombre:", f"{self.usuario.nombre} {self.usuario.apellido}"),
            ("Dirección:", self.usuario.direccion),
            ("Teléfono:", self.usuario.telefono1),
            ("Rol:", self.usuario.perfil.description)
        ]

        for label, value in details:
            detail_frame = ttk.Frame(profile_frame)
            detail_frame.pack(fill=tk.X, pady=2)
            ttk.Label(
                detail_frame,
                text=label,
                width=15,
                font=const.FONT_TEXT_BOLD
            ).pack(side=tk.LEFT)
            ttk.Label(
                detail_frame,
                text=str(value),
                font=const.FONT_TEXT
            ).pack(side=tk.LEFT)

    def manage_users(self):
        """Administración de usuarios existentes"""
        self.clear_content()
        label = ttk.Label(self.content_frame, text="Administración de Usuarios", font=const.FONT_HEADER)
        label.pack(pady=const.PAD_SMALL)
        # TODO: Implementar la vista de administración de usuarios

    def new_credit(self):
        """Crear nuevo crédito"""
        self.clear_content()
        label = ttk.Label(self.content_frame, text="Nuevo Crédito", font=const.FONT_HEADER)
        label.pack(pady=const.PAD_SMALL)
        # TODO: Implementar el formulario de nuevo crédito

    def manage_credits(self):
        """Administrar créditos existentes"""
        self.clear_content()
        label = ttk.Label(self.content_frame, text="Administración de Créditos", font=const.FONT_HEADER)
        label.pack(pady=const.PAD_SMALL)
        # TODO: Implementar la vista de administración de créditos

    def new_investment(self):
        """Crear nueva inversión"""
        self.clear_content()
        label = ttk.Label(self.content_frame, text="Nueva Inversión", font=const.FONT_HEADER)
        label.pack(pady=const.PAD_SMALL)
        # TODO: Implementar el formulario de nueva inversión

    def manage_investments(self):
        """Administrar inversiones existentes"""
        self.clear_content()
        label = ttk.Label(self.content_frame, text="Administración de Inversiones", font=const.FONT_HEADER)
        label.pack(pady=const.PAD_SMALL)
        # TODO: Implementar la vista de administración de inversiones

    def show_portfolio_status(self):
        """Mostrar estado de la cartera"""
        self.clear_content()
        label = ttk.Label(self.content_frame, text="Estado de Cartera", font=const.FONT_HEADER)
        label.pack(pady=const.PAD_SMALL)
        # TODO: Implementar el reporte de estado de cartera

    def show_credits_report(self):
        """Mostrar reporte de créditos"""
        self.clear_content()
        label = ttk.Label(self.content_frame, text="Reporte de Créditos", font=const.FONT_HEADER)
        label.pack(pady=const.PAD_SMALL)
        # TODO: Implementar el reporte de créditos

    def show_investments_report(self):
        """Mostrar reporte de inversiones"""
        self.clear_content()
        label = ttk.Label(self.content_frame, text="Reporte de Inversiones", font=const.FONT_HEADER)
        label.pack(pady=const.PAD_SMALL)
        # TODO: Implementar el reporte de inversiones

    # Nuevos métodos para las funcionalidades del menú
    def consulta_usuarios(self):
        """Consulta de usuarios"""
        from .gui_user import RegistroForm
        
        self.clear_content()
        
        # Crear el frame para el formulario con estilos consistentes
        form_frame = ttk.Frame(
            self.content_frame,
            padding=const.PAD_MEDIUM
        )
        form_frame.pack(
            fill=tk.BOTH,
            expand=True,
            padx=const.PAD_LARGE,
            pady=const.PAD_LARGE
        )
        
        # Crear el formulario en modo consulta
        RegistroForm(form_frame, self.usuario, self.controller, "consulta")

    def desactivar_usuario(self):
        """Desactivación de usuarios"""
        from .gui_user import RegistroForm
        
        self.clear_content()
        
        # Crear el frame para el formulario con estilos consistentes
        form_frame = ttk.Frame(
            self.content_frame,
            padding=const.PAD_MEDIUM
        )
        form_frame.pack(
            fill=tk.BOTH,
            expand=True,
            padx=const.PAD_LARGE,
            pady=const.PAD_LARGE
        )
        
        # Crear el formulario en modo desactivación
        RegistroForm(form_frame, self.usuario, self.controller, "desactivacion")

    def show_calculator(self):
        """Mostrar calculadora"""
        self.clear_content()
        label = ttk.Label(self.content_frame, text="Calculadora", font=const.FONT_HEADER)
        label.pack(pady=const.PAD_SMALL)
        # TODO: Implementar calculadora

    def consulta_credito(self):
        """Consulta de créditos"""
        self.clear_content()
        label = ttk.Label(self.content_frame, text="Consulta de Créditos", font=const.FONT_HEADER)
        label.pack(pady=const.PAD_SMALL)
        # TODO: Implementar consulta de créditos

    def asignacion_credito(self):
        """Asignación de créditos"""
        self.clear_content()
        label = ttk.Label(self.content_frame, text="Asignación de Créditos", font=const.FONT_HEADER)
        label.pack(pady=const.PAD_SMALL)
        # TODO: Implementar asignación de créditos

    def modificacion_credito(self):
        """Modificación de créditos"""
        self.clear_content()
        label = ttk.Label(self.content_frame, text="Modificación de Créditos", font=const.FONT_HEADER)
        label.pack(pady=const.PAD_SMALL)
        # TODO: Implementar modificación de créditos

    def refinanciacion_credito(self):
        """Refinanciación de créditos"""
        self.clear_content()
        label = ttk.Label(self.content_frame, text="Refinanciación de Créditos", font=const.FONT_HEADER)
        label.pack(pady=const.PAD_SMALL)
        # TODO: Implementar refinanciación de créditos

    def reasignacion_credito(self):
        """Reasignación de créditos"""
        self.clear_content()
        label = ttk.Label(self.content_frame, text="Reasignación de Créditos", font=const.FONT_HEADER)
        label.pack(pady=const.PAD_SMALL)
        # TODO: Implementar reasignación de créditos

    def consulta_inversion(self):
        """Consulta de inversiones"""
        self.clear_content()
        label = ttk.Label(self.content_frame, text="Consulta de Inversiones", font=const.FONT_HEADER)
        label.pack(pady=const.PAD_SMALL)
        # TODO: Implementar consulta de inversiones

    def estados_inversion(self):
        """Estados de inversiones"""
        self.clear_content()
        label = ttk.Label(self.content_frame, text="Estados de Inversiones", font=const.FONT_HEADER)
        label.pack(pady=const.PAD_SMALL)
        # TODO: Implementar estados de inversiones

    def recaudo_cuota(self):
        """Recaudo de cuotas"""
        self.clear_content()
        label = ttk.Label(self.content_frame, text="Recaudo de Cuotas", font=const.FONT_HEADER)
        label.pack(pady=const.PAD_SMALL)
        # TODO: Implementar recaudo de cuotas

    def recaudo_abonos(self):
        """Recaudo de abonos"""
        self.clear_content()
        label = ttk.Label(self.content_frame, text="Recaudo de Abonos", font=const.FONT_HEADER)
        label.pack(pady=const.PAD_SMALL)
        # TODO: Implementar recaudo de abonos

    def recaudo_cancelacion(self):
        """Recaudo de cancelaciones"""
        self.clear_content()
        label = ttk.Label(self.content_frame, text="Recaudo de Cancelaciones", font=const.FONT_HEADER)
        label.pack(pady=const.PAD_SMALL)
        # TODO: Implementar recaudo de cancelaciones

    def show_collection_report(self):
        """Mostrar reporte de recaudos"""
        self.clear_content()
        label = ttk.Label(self.content_frame, text="Reporte de Recaudos", font=const.FONT_HEADER)
        label.pack(pady=const.PAD_SMALL)
        # TODO: Implementar reporte de recaudos

    def show_delinquency_report(self):
        """Mostrar reporte de morosidad"""
        self.clear_content()
        label = ttk.Label(self.content_frame, text="Reporte de Morosidad", font=const.FONT_HEADER)
        label.pack(pady=const.PAD_SMALL)
        # TODO: Implementar reporte de morosidad

    def show_analysis(self):
        """Mostrar análisis"""
        self.clear_content()
        label = ttk.Label(self.content_frame, text="Análisis", font=const.FONT_HEADER)
        label.pack(pady=const.PAD_SMALL)
        # TODO: Implementar análisis

    def show_config(self):
        """Mostrar configuración"""
        self.clear_content()
        label = ttk.Label(self.content_frame, text="Configuración", font=const.FONT_HEADER)
        label.pack(pady=const.PAD_SMALL)
        # TODO: Implementar configuración

    def show_returns_report(self):
        """Mostrar reporte de rendimientos"""
        self.clear_content()
        label = ttk.Label(self.content_frame, text="Reporte de Rendimientos", font=const.FONT_HEADER)
        label.pack(pady=const.PAD_SMALL)
        # TODO: Implementar reporte de rendimientos

    def logout(self):
        """Cierra la sesión actual y vuelve a la pantalla de login"""
        self.root.destroy()
        # La ventana de login se mostrará automáticamente al destruir esta ventana
