import tkinter as tk
from tkinter import ttk, messagebox
from . import constants as const
from gestor_creditos.model.user import Usuario, Cliente, Inversionista, Perfil
from gestor_creditos.model.dbUser import DbUser
from gestor_creditos.model.logger_config import LoggerManager, LogCategory
from gestor_creditos.controller.application_controller import ApplicationController as ctl

class RegistroForm:
    """Formulario para el registro de usuarios"""
    
    def __init__(self, parent_frame, usuario_admin, controller, modo="nuevo"):
        self.parent_frame = parent_frame
        self.usuario_admin = usuario_admin
        self.controller = ctl() if controller is None else controller
        self.logger = LoggerManager.get_logger(LogCategory.USUARIOS)
        
        # Crear el frame principal con estilos
        self.main_frame = ttk.Frame(
            self.parent_frame,
            padding=const.PAD_SMALL
        )
        self.main_frame.pack(
            fill=tk.BOTH,
            expand=True,
            padx=const.PAD_MEDIUM,
            pady=const.PAD_MEDIUM
        )
        
        # Crear los frames para cada modo
        self.frame_nuevo = ttk.LabelFrame(
            self.main_frame,
            padding=const.PAD_MEDIUM
        )
        self.frame_consulta = ttk.LabelFrame(
            self.main_frame,
            padding=const.PAD_MEDIUM
        )
        self.frame_desactivacion = ttk.LabelFrame(
            self.main_frame,
            padding=const.PAD_MEDIUM
        )
        
        # Mostrar solo el frame correspondiente al modo con título apropiado
        if modo == "nuevo":
            self.frame_nuevo['text'] = "Registro de Nuevo Usuario"
            self.frame_nuevo.pack(fill=tk.BOTH, expand=True, padx=const.PAD_MEDIUM, pady=const.PAD_MEDIUM)
        elif modo == "consulta":
            self.frame_consulta['text'] = "Consulta de Usuarios"
            self.frame_consulta.pack(fill=tk.BOTH, expand=True, padx=const.PAD_MEDIUM, pady=const.PAD_MEDIUM)
        elif modo == "desactivacion":
            self.frame_desactivacion['text'] = "Desactivación de Usuarios"
            self.frame_desactivacion.pack(fill=tk.BOTH, expand=True, padx=const.PAD_MEDIUM, pady=const.PAD_MEDIUM)
        
        # Inicializar la interfaz según el modo
        if modo == "nuevo":
            self.create_form()  # Para nuevo usuario
        elif modo == "consulta":
            self.create_consulta_interface()
        elif modo == "desactivacion":
            self.create_desactivacion_interface()
        
    def create_form(self):
        """Crea el formulario de registro"""
        # Usar el frame de nuevo usuario
        self.main_frame = self.frame_nuevo
        
        
        # Título
        title_label = ttk.Label(
            self.main_frame,
            text="Registro de Nuevo Usuario",
            font=const.FONT_TITLE,
            style='Header.TLabel'
        )
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, const.PAD_LARGE))
        
        # Tipo de usuario
        ttk.Label(
            self.main_frame,
            text="Tipo de Usuario:",
            font=const.FONT_LABEL
        ).grid(row=1, column=0, sticky="e", pady=const.PAD_SMALL)
        
        self.tipo_var = tk.StringVar(value="3")  # Iniciar con Cliente seleccionado
        tipos_frame = ttk.Frame(self.main_frame)
        tipos_frame.grid(row=1, column=1, sticky="w", pady=const.PAD_SMALL)
        
        ttk.Radiobutton(
            tipos_frame, 
            text="Cliente", 
            variable=self.tipo_var, 
            value="3",  # Cambiado a 3 para Cliente
            command=self.toggle_fields
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Radiobutton(
            tipos_frame, 
            text="Inversionista", 
            variable=self.tipo_var, 
            value="2",  # 2 para Inversionista
            command=self.toggle_fields
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Radiobutton(
            tipos_frame, 
            text="Administrador", 
            variable=self.tipo_var, 
            value="1",  # 1 para Administrador
            command=self.toggle_fields
        ).pack(side=tk.LEFT, padx=5)
        
        
        
        # Campos básicos
        self.create_basic_fields()
        
        # Campos específicos
        self.create_specific_fields()
        
        # Botones
        self.create_buttons()
        
        # Inicialmente mostrar/ocultar campos según el tipo seleccionado
        self.toggle_fields()
        
    def format_number(self, event=None):
        """Formatea el número con separadores de miles"""
        entry = event.widget
        text = entry.get().replace(".", "")  # Removemos los puntos existentes
        
        # Verificar que solo sean números
        if not text.isdigit() and text != "":
            # Si no es un número, eliminamos el último carácter
            entry.delete(len(text)-1, tk.END)
            return
        
        # Si está vacío, no hacemos nada
        if text == "":
            return
            
        # Convertimos a número y formateamos
        num = int(text)
        formatted = "{:,}".format(num).replace(",", ".")
        
        # Actualizamos el entry evitando recursión
        entry.delete(0, tk.END)
        entry.insert(0, formatted)
        
    def get_clean_id(self):
        """Obtiene el ID sin formato"""
        return self.id_entry.get().replace(".", "")
        
    def format_title_case(self, event):
        """Formatea el texto a Title Case"""
        widget = event.widget
        current_text = widget.get()
        widget.delete(0, tk.END)
        widget.insert(0, current_text.title())

    def create_basic_fields(self):
        """Crea los campos básicos del formulario"""
        # Identificación
        ttk.Label(
            self.main_frame,
            text="Identificación:",
            font=const.FONT_LABEL
        ).grid(row=2, column=0, sticky="e", pady=const.PAD_SMALL)
        
        self.id_entry = ttk.Entry(
            self.main_frame,
            font=const.FONT_ENTRY,
            width=const.ENTRY_WIDTH,
            justify='right'  # Alineación a la derecha para números
        )
        self.id_entry.grid(row=2, column=1, sticky="ew", pady=const.PAD_SMALL)
        
        # Vincular eventos para el formateo
        self.id_entry.bind('<KeyRelease>', self.format_number)
        # Seleccionar todo el texto al hacer focus
        self.id_entry.bind('<FocusIn>', lambda e: e.widget.select_range(0, tk.END))
        
        # Nombre
        ttk.Label(
            self.main_frame,
            text="Nombre:",
            font=const.FONT_LABEL
        ).grid(row=3, column=0, sticky="e", pady=const.PAD_SMALL)
        self.nombre_entry = ttk.Entry(
            self.main_frame,
            font=const.FONT_ENTRY,
            width=const.ENTRY_WIDTH
        )
        # Bind event to format name as title case while typing
        self.nombre_entry.bind('<KeyRelease>', self.format_title_case)
        self.nombre_entry.grid(row=3, column=1, sticky="ew", pady=const.PAD_SMALL)
        
        # Apellido
        ttk.Label(
            self.main_frame,
            text="Apellido:",
            font=const.FONT_LABEL
        ).grid(row=4, column=0, sticky="e", pady=const.PAD_SMALL)
        self.apellido_entry = ttk.Entry(
            self.main_frame,
            font=const.FONT_ENTRY,
            width=const.ENTRY_WIDTH
        )
        self.apellido_entry.bind('<KeyRelease>', self.format_title_case)
        self.apellido_entry.grid(row=4, column=1, sticky="ew", pady=const.PAD_SMALL)
        
        # Dirección
        ttk.Label(
            self.main_frame,
            text="Dirección:",
            font=const.FONT_LABEL
        ).grid(row=5, column=0, sticky="e", pady=const.PAD_SMALL)
        self.direccion_entry = ttk.Entry(
            self.main_frame,
            font=const.FONT_ENTRY,
            width=const.ENTRY_WIDTH
        )
        self.direccion_entry.grid(row=5, column=1, sticky="ew", pady=const.PAD_SMALL)
        
        # Teléfono 1
        ttk.Label(
            self.main_frame,
            text="Teléfono:",
            font=const.FONT_LABEL
        ).grid(row=6, column=0, sticky="e", pady=const.PAD_SMALL)
        self.telefono1_entry = ttk.Entry(
            self.main_frame,
            font=const.FONT_ENTRY,
            width=const.ENTRY_WIDTH
        )
        self.telefono1_entry.grid(row=6, column=1, sticky="ew", pady=const.PAD_SMALL)
        
    def create_specific_fields(self):
        """Crea los campos específicos para cada tipo de usuario"""
        # Frame para campos de cliente
        self.cliente_frame = ttk.LabelFrame(
            self.main_frame,
            text="Información de Cliente",
            padding=const.PAD_SMALL
        )
        self.cliente_frame.grid(row=7, column=0, columnspan=2, sticky="ew", pady=const.PAD_MEDIUM)
        
        # Campos de cliente
        ttk.Label(
            self.cliente_frame,
            text="Teléfono 2:",
            font=const.FONT_LABEL
        ).grid(row=0, column=0, sticky="e", pady=const.PAD_SMALL)
        self.telefono2_entry = ttk.Entry(
            self.cliente_frame,
            font=const.FONT_ENTRY,
            width=const.ENTRY_WIDTH
        )
        self.telefono2_entry.grid(row=0, column=1, sticky="ew", pady=const.PAD_SMALL)
        
        ttk.Label(self.cliente_frame, text="Origen:").grid(row=1, column=0, sticky="e", pady=5)
        self.origen_entry = ttk.Entry(self.cliente_frame)
        self.origen_entry.grid(row=1, column=1, sticky="ew", pady=5)
        
        ttk.Label(self.cliente_frame, text="Correo:").grid(row=2, column=0, sticky="e", pady=5)
        self.correo_entry = ttk.Entry(self.cliente_frame)
        self.correo_entry.grid(row=2, column=1, sticky="ew", pady=5)
        
        ttk.Label(self.cliente_frame, text="Empresa:").grid(row=3, column=0, sticky="e", pady=5)
        self.empresa_entry = ttk.Entry(self.cliente_frame)
        self.empresa_entry.grid(row=3, column=1, sticky="ew", pady=5)
        self.empresa_entry.bind('<KeyRelease>', self.format_title_case)
        
        # Frame para campos de inversionista
        self.inver_frame = ttk.LabelFrame(self.main_frame, text="Información de Inversionista")
        self.inver_frame.grid(row=8, column=0, columnspan=2, sticky="ew", pady=10)
        
        # Campos de inversionista
        ttk.Label(self.inver_frame, text="Usuario:").grid(row=0, column=0, sticky="e", pady=5)
        self.username_entry = ttk.Entry(self.inver_frame)
        self.username_entry.grid(row=0, column=1, sticky="ew", pady=5)
        
        ttk.Label(self.inver_frame, text="Saldo Inicial:").grid(row=1, column=0, sticky="e", pady=5)
        self.saldo_entry = ttk.Entry(self.inver_frame)
        self.saldo_entry.grid(row=1, column=1, sticky="ew", pady=5)
        
        ttk.Label(self.inver_frame, text="Tipo:").grid(row=2, column=0, sticky="e", pady=5)
        self.tipo_inver_var = tk.StringVar(value="1")
        tipo_frame = ttk.Frame(self.inver_frame)
        tipo_frame.grid(row=2, column=1, sticky="w", pady=5)
        ttk.Radiobutton(tipo_frame, text="Tipo 1", variable=self.tipo_inver_var, value="1").pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(tipo_frame, text="Tipo 2", variable=self.tipo_inver_var, value="2").pack(side=tk.LEFT, padx=5)
        
    def create_buttons(self):
        """Crea los botones del formulario"""
        button_frame = ttk.Frame(self.main_frame)
        button_frame.grid(row=9, column=0, columnspan=2, pady=const.PAD_SMALL)
        
        ttk.Button(
            button_frame,
            text="Guardar",
            command=self.save_user,
            style='Accent.TButton',
            width=const.BUTTON_WIDTH
        ).pack(side=tk.LEFT, padx=const.PAD_MEDIUM)
        
        ttk.Button(
            button_frame,
            text="Limpiar",
            command=self.clear_form,
            width=const.BUTTON_WIDTH
        ).pack(side=tk.LEFT, padx=const.PAD_MEDIUM)
        
    def toggle_fields(self):
        """Muestra u oculta campos según el tipo de usuario seleccionado"""
        tipo = self.tipo_var.get()
        
        if tipo == "3":  # Cliente
            self.cliente_frame.grid()
            self.inver_frame.grid_remove()
        elif tipo == "2":  # Inversionista
            self.cliente_frame.grid_remove()
            self.inver_frame.grid()
        elif tipo == "1":  # Administrador
            self.cliente_frame.grid_remove()
            self.inver_frame.grid_remove()
            
    def validate_fields(self):
        """Valida que los campos requeridos estén completos"""
        # Validar campos básicos
        clean_id = self.get_clean_id()
        
        if not clean_id:
            messagebox.showerror("Error", "La identificación es obligatoria")
            return False
            
        if not clean_id.isdigit():
            messagebox.showerror("Error", "La identificación debe ser un número")
            return False
            
        if not all([
            self.nombre_entry.get().strip(),
            self.apellido_entry.get().strip(),
            self.direccion_entry.get().strip(),
            self.telefono1_entry.get().strip(),
        ]):
            messagebox.showerror("Error", "Todos los campos básicos son obligatorios")
            return False
            
        tipo = self.tipo_var.get()
        
        # Validar campos de cliente
        if tipo == "3" and not all([
            #self.telefono2_entry.get().strip(),
            self.origen_entry.get().strip(),
            self.correo_entry.get().strip()
            #self.empresa_entry.get().strip()
        ]):
            messagebox.showerror("Error", "Todos los campos de cliente son obligatorios")
            return False
            
        # Validar campos de inversionista
        if tipo == "2" and not all([
            self.username_entry.get().strip(),
            self.saldo_entry.get().strip()
        ]):
            messagebox.showerror("Error", "Todos los campos de inversionista son obligatorios")
            return False
            
        return True
        
    def save_user(self):
        """Guarda el usuario en la base de datos"""
        if not self.validate_fields():
            return
            
        try:
            # Crear el perfil según el tipo seleccionado
            tipo = self.tipo_var.get()
            perfil = Perfil(
                id_perfil=int(tipo),
                description="Cliente" if tipo == "3" else "Inversionista" if tipo == "2" else "Administrador"
                
            )
            
            # Datos básicos del usuario
            user_data = {
                'identificacion': self.get_clean_id(),  # Usar el ID sin formato
                'nombre': self.nombre_entry.get().strip().title(),
                'apellido': self.apellido_entry.get().strip().title(),
                'direccion': self.direccion_entry.get().strip().title(),
                'telefono1': self.telefono1_entry.get().strip().title(),
                'estado': 1,  # Por defecto, el usuario está activo
                'perfil': perfil
            }
            
            # Crear el usuario según su tipo
            if tipo == "3":  # Cliente
                # Add username equal to identification for type 3
                
                usuario = Cliente(
                    **user_data,
                    telefono2=self.telefono2_entry.get().strip(),
                    origen=self.origen_entry.get().strip().title(),
                    correo=self.correo_entry.get().strip(),
                    empresa=self.empresa_entry.get().strip().title(),
                )
                usuario.perfil.username = user_data['identificacion']  # Username igual a identificación
            elif tipo == "2":  # Inversionista
                usuario = Inversionista(
                    **user_data,
                    user_name=self.username_entry.get().strip(),
                    saldo=float(self.saldo_entry.get().strip()),
                    tipo_usuario=self.tipo_inver_var.get()
                )
            elif tipo == "1":  # Administrador
                usuario = Usuario(**user_data)
            
            # Guardar en la base de datos usando el controlador
            success, message = self.controller.crear_usuario(usuario)
            
            if success:
                messagebox.showinfo("Éxito", message)
                self.clear_form()
            else:
                messagebox.showerror("Error", message)
                
        except Exception as e:
            self.logger.error(f"Error al guardar usuario: {str(e)}")
            messagebox.showerror("Error", f"Error al guardar: {str(e)}")
            
    def clear_form(self):
        """Limpia todos los campos del formulario"""
        # Limpiar campos básicos
        for entry in [
            self.id_entry,
            self.nombre_entry,
            self.apellido_entry,
            self.direccion_entry,
            self.telefono1_entry
        ]:
            entry.delete(0, tk.END)
            
        # Limpiar campos de cliente
        for entry in [
            self.telefono2_entry,
            self.origen_entry,
            self.correo_entry,
            self.empresa_entry
        ]:
            entry.delete(0, tk.END)
            
        # Limpiar campos de inversionista
        self.username_entry.delete(0, tk.END)
        self.saldo_entry.delete(0, tk.END)
        self.tipo_inver_var.set("1")
        
        # Restablecer tipo de usuario
        self.tipo_var.set("3")
        self.toggle_fields()

    def create_consulta_interface(self):
        """Crea la interfaz de consulta de usuarios"""
        # Usar el frame de consulta
        frame_consulta = self.frame_consulta

        # Frame de búsqueda
        frame_busqueda = ttk.LabelFrame(frame_consulta, text="Búsqueda", padding=const.PAD_MEDIUM)
        frame_busqueda.pack(fill=tk.X, pady=const.PAD_MEDIUM)

        # Criterios de búsqueda
        ttk.Label(
            frame_busqueda,
            text="Buscar por:",
            font=const.FONT_LABEL
        ).pack(side=tk.LEFT, padx=const.PAD_SMALL)

        self.busqueda_var = tk.StringVar(value="identificacion")
        opciones = ttk.Combobox(
            frame_busqueda,
            textvariable=self.busqueda_var,
            values=["Identificación", "Nombre", "Apellido", "Perfil"],
            state="readonly",
            width=15
        )
        opciones.pack(side=tk.LEFT, padx=const.PAD_SMALL)

        self.busqueda_entry = ttk.Entry(
            frame_busqueda,
            font=const.FONT_ENTRY,
            width=const.ENTRY_WIDTH
        )
        self.busqueda_entry.pack(side=tk.LEFT, padx=const.PAD_SMALL)

        ttk.Button(
            frame_busqueda,
            text="Buscar",
            command=self.buscar_usuario,
            width=const.BUTTON_WIDTH
        ).pack(side=tk.LEFT, padx=const.PAD_SMALL)

        # Tabla de resultados
        frame_resultados = ttk.LabelFrame(frame_consulta, text="Resultados", padding=const.PAD_MEDIUM)
        frame_resultados.pack(fill=tk.BOTH, expand=True, pady=const.PAD_MEDIUM)

        # Crear Treeview
        columns = ('ID', 'Nombre', 'Apellido', 'Dirección', 'Teléfono', 'Perfil', 'Estado')
        self.tabla = ttk.Treeview(frame_resultados, columns=columns, show='headings')
        
        # Configurar columnas
        for col in columns:
            self.tabla.heading(col, text=col)
            self.tabla.column(col, width=100)

        # Scrollbars
        scrolly = ttk.Scrollbar(frame_resultados, orient=tk.VERTICAL, command=self.tabla.yview)
        scrollx = ttk.Scrollbar(frame_resultados, orient=tk.HORIZONTAL, command=self.tabla.xview)
        self.tabla.configure(yscrollcommand=scrolly.set, xscrollcommand=scrollx.set)

        # Empaquetar tabla y scrollbars
        scrollx.pack(side=tk.BOTTOM, fill=tk.X)
        scrolly.pack(side=tk.RIGHT, fill=tk.Y)
        self.tabla.pack(fill=tk.BOTH, expand=True)

    def create_desactivacion_interface(self):
        """Crea la interfaz de desactivación de usuarios"""
        # Usar el frame de desactivación
        frame_desactivacion = self.frame_desactivacion

        # Frame de búsqueda
        frame_busqueda = ttk.LabelFrame(frame_desactivacion, text="Seleccionar Usuario", padding=const.PAD_MEDIUM)
        frame_busqueda.pack(fill=tk.X, pady=const.PAD_MEDIUM)

        ttk.Label(
            frame_busqueda,
            text="Identificación:",
            font=const.FONT_LABEL
        ).pack(side=tk.LEFT, padx=const.PAD_SMALL)

        self.id_desactivar = ttk.Entry(
            frame_busqueda,
            font=const.FONT_ENTRY,
            width=20
        )
        self.id_desactivar.pack(side=tk.LEFT, padx=const.PAD_SMALL)

        ttk.Button(
            frame_busqueda,
            text="Buscar",
            command=self.buscar_para_desactivar,
            width=const.BUTTON_WIDTH
        ).pack(side=tk.LEFT, padx=const.PAD_SMALL)

        # Frame de información del usuario
        self.frame_info = ttk.LabelFrame(frame_desactivacion, text="Información del Usuario", padding=const.PAD_MEDIUM)
        self.frame_info.pack(fill=tk.BOTH, expand=True, pady=const.PAD_MEDIUM)

        # Labels para mostrar la información
        self.info_labels = {}
        campos = ['Nombre', 'Apellido', 'Dirección', 'Teléfono', 'Perfil']
        for i, campo in enumerate(campos):
            ttk.Label(
                self.frame_info,
                text=f"{campo}:",
                font=const.FONT_LABEL
            ).grid(row=i, column=0, sticky='e', padx=const.PAD_SMALL, pady=const.PAD_SMALL)
            
            self.info_labels[campo] = ttk.Label(
                self.frame_info,
                text="",
                font=const.FONT_TEXT
            )
            self.info_labels[campo].grid(row=i, column=1, sticky='w', padx=const.PAD_SMALL, pady=const.PAD_SMALL)

        # Frame para el botón de desactivación
        frame_botones = ttk.Frame(frame_desactivacion)
        frame_botones.pack(pady=const.PAD_LARGE)

        self.btn_desactivar = ttk.Button(
            frame_botones,
            text="Desactivar Usuario",
            command=self.desactivar_usuario,
            width=const.BUTTON_WIDTH
        )
        self.btn_desactivar.pack()
        self.btn_desactivar['state'] = 'disabled'

    def buscar_usuario(self):
        """Busca usuarios según el criterio seleccionado"""
        criterio = self.busqueda_var.get().lower()
        valor = self.busqueda_entry.get()
        
        if not valor:
            messagebox.showwarning("Advertencia", "Por favor ingrese un valor para buscar")
            return

        # Limpiar tabla
        for item in self.tabla.get_children():
            self.tabla.delete(item)

        try:
            # Obtener usuarios según el criterio
            usuarios, message = self.controller.buscar_usuarios(
                criterio,
                valor         
            )
            if not usuarios:
                messagebox.showinfo("Info", message)
                return

            if not usuarios:
                messagebox.showinfo("Información", "No se encontraron usuarios")
                return

            # Llenar tabla con resultados
            for usuario in usuarios:
                self.tabla.insert('', 'end', values=(
                    usuario.identificacion,
                    usuario.nombre.title(),
                    usuario.apellido.title(),
                    usuario.direccion.title(),
                    usuario.telefono1,
                    usuario.perfil.description,
                    "Activo" if usuario.estado else "Inactivo"
                ))

        except Exception as e:
            messagebox.showerror("Error", f"Error al buscar usuarios: {str(e)}")

    def buscar_para_desactivar(self):
        """Busca un usuario específico para desactivar"""
        id_usuario = self.id_desactivar.get().replace(".", "")  # Remover puntos
        
        if not id_usuario:
            messagebox.showwarning("Advertencia", "Por favor ingrese una identificación")
            return
            
        if not id_usuario.isdigit():
            messagebox.showwarning("Advertencia", "La identificación debe ser un número")
            return

        try:
            usuario, message = self.db_user.get_user_by_id(
                id_usuario,
                self.usuario_admin.perfil.username,
                "admin123"  # Esto debería venir de configuración
            )
            if not usuario:
                messagebox.showerror("Error", message)
                return

            if not usuario:
                messagebox.showinfo("Información", "Usuario no encontrado")
                self.limpiar_info_desactivacion()
                return

            # Mostrar información del usuario
            self.info_labels['Nombre'].config(text=usuario.nombre)
            self.info_labels['Apellido'].config(text=usuario.apellido)
            self.info_labels['Dirección'].config(text=usuario.direccion)
            self.info_labels['Teléfono'].config(text=usuario.telefono1)
            self.info_labels['Perfil'].config(text=usuario.perfil.description)

            # Habilitar botón de desactivación
            self.btn_desactivar['state'] = 'normal'

        except Exception as e:
            messagebox.showerror("Error", f"Error al buscar usuario: {str(e)}")
            self.limpiar_info_desactivacion()

    def desactivar_usuario(self):
        """Desactiva el usuario seleccionado"""
        id_usuario = self.id_desactivar.get()
        
        if not id_usuario:
            return

        if messagebox.askyesno("Confirmar", "¿Está seguro de desactivar este usuario?"):
            try:
                success, message = self.db_user.desactivar_usuario(
                    id_usuario,
                    self.usuario_admin.perfil.username,
                    "admin123"  # Esto debería venir de configuración
                )
                if success:
                    messagebox.showinfo("Éxito", message)
                    self.limpiar_info_desactivacion()
                else:
                    messagebox.showerror("Error", message)
            except Exception as e:
                messagebox.showerror("Error", f"Error al desactivar usuario: {str(e)}")

    def limpiar_info_desactivacion(self):
        """Limpia la información mostrada en la pestaña de desactivación"""
        self.id_desactivar.delete(0, tk.END)
        for label in self.info_labels.values():
            label.config(text="")
        self.btn_desactivar['state'] = 'disabled'
