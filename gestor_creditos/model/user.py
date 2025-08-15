# --- Clase para manejar el Rol/Perfil (Composición) ---
class Perfil:
    """Representa el perfil o rol de un usuario en el sistema, según la tabla 'perfil'."""
    def __init__(self, id_perfil: int, description: str, username: str = None):
        self.id_perfil = id_perfil
        self.description = description
        self.username = username  # Ahora se puede pasar como parámetro opcional
        self.password = None  # Inicializar la contraseña como None, se asignará después

    def __str__(self):
        return f"Perfil: {self.description} (ID: {self.id_perfil}) - Usuario: {self.username}"
    
# --- Clase Padre ---
class Usuario:
    """
    Clase base que representa a una persona en el sistema. Corresponde a la tabla 'usuario'.
    """
    def __init__(self, identificacion: str, nombre: str, apellido: str, direccion: str, telefono1: str, perfil: Perfil, estado: bool):
        self.identificacion = identificacion
        self.nombre = nombre
        self.apellido = apellido
        self.direccion = direccion
        self.telefono1 = telefono1
        self.estado = estado
        self.perfil = perfil  # Composición: El usuario TIENE UN perfil

    def mostrar_informacion(self):
        """Muestra la información básica del usuario."""
        print("--- Información de Usuario ---")
        print(f"Identificación: {self.identificacion}")
        print(f"Nombre Completo: {self.nombre} {self.apellido}")
        print(f"Rol del Sistema: {self.perfil.description}")

    def __str__(self):
        return f"{self.nombre} {self.apellido} ({self.identificacion})"

# --- Clases Hijas (Herencia) ---
class Cliente(Usuario):
    """
    Representa a un cliente (deudor). Hereda de Usuario y añade campos de la tabla 'cliente'.
    """
    def __init__(self, identificacion: str, nombre: str, apellido: str, direccion: str, telefono1: str, perfil: Perfil,
                 telefono2: str, origen: str, correo: str, empresa: str, estado: bool = True):
        super().__init__(identificacion, nombre, apellido, direccion, telefono1, perfil, estado)
        self.telefono2 = telefono2
        self.origen = origen
        self.correo = correo
        self.empresa = empresa
        self.creditos = []  # Lista para almacenar los créditos del cliente

    def mostrar_informacion(self):
        super().mostrar_informacion()
        print("--- Detalles Específicos del Cliente ---")
        print(f"Correo Electrónico: {self.correo}")
        print(f"Empresa: {self.empresa}")
        print(f"Número de Créditos: {len(self.creditos)}")

    def agregar_credito(self, credito):
        """
        Agrega un nuevo crédito a la lista de créditos del cliente.
        
        Args:
            credito: Objeto de tipo Credito a agregar
        """
        if credito not in self.creditos:
            self.creditos.append(credito)

    def obtener_creditos(self):
        """
        Retorna la lista de créditos del cliente.
        
        Returns:
            List[Credito]: Lista de créditos del cliente
        """
        return self.creditos

    def obtener_creditos_activos(self):
        """
        Retorna la lista de créditos activos del cliente.
        Returns:
            List[Credito]: Lista de créditos activos
        """
        return [credito for credito in self.creditos if credito.estado == 1]

    def obtener_total_deuda(self):
        """
        Calcula el total de la deuda sumando los saldos de todos los créditos activos.
        Returns:
            Decimal: Monto total de la deuda
        """
        from decimal import Decimal
        return sum(
            (credito.calcular_saldo_actual() 
             for credito in self.creditos 
             if credito.estado == 1),
            Decimal('0')
        )

    def tiene_creditos_activos(self):
        """
        Verifica si el cliente tiene créditos activos.
        Returns:
            bool: True si tiene créditos activos, False en caso contrario
        """
        return any(credito.estado == 1 for credito in self.creditos)

class Inversionista(Usuario):
    """
    Representa a un inversionista. Hereda de Usuario y añade campos de la tabla 'inversionista'.
    """
    def __init__(self, identificacion: str, nombre: str, apellido: str, direccion: str, telefono1: str, perfil: Perfil,
                 user_name: str, saldo: float, tipo_usuario: str, estado: bool = True):
        super().__init__(identificacion, nombre, apellido, direccion, telefono1, perfil, estado)
        self.user_name = user_name
        self.saldo = saldo
        self.tipo_usuario = tipo_usuario
        self.creditos = []  # Lista para almacenar los créditos del inversionista

    def mostrar_informacion(self):
        super().mostrar_informacion()
        print("--- Detalles Específicos del Inversionista ---")
        print(f"Nombre de Usuario: {self.user_name}")
        print(f"Saldo Actual: ${self.saldo:,.2f}")