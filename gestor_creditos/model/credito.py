from datetime import datetime, date, timedelta
from typing import Optional, List
from decimal import Decimal
from dateutil.relativedelta import relativedelta

class DetalleCredito:
    def __init__(self,
                 numero_cuota: int,
                 cuota: Decimal,
                 capital: Decimal,
                 interes: Decimal,
                 saldo: Decimal,
                 fecha_vencimiento: date,
                 credito_id: int,
                 inversionista_id: Optional[int] = None,
                 condicion_cuota: int = 1):
        self.id: Optional[int] = None  # consec en la BD
        self.fila = numero_cuota  # fila en la BD
        self.credito_id = credito_id  # codCredito en la BD
        self.inversionista_id = inversionista_id  # codInver en la BD para detallecreditoinver
        
        # Información financiera
        self.cuota = cuota
        self.capital = capital
        self.interes = interes
        self.saldo = saldo
        self.saldo_cuota: Optional[Decimal] = None  # saldocuota en la BD
        
        # Fechas y estado
        self.fecha_vencimiento = fecha_vencimiento  # fechaCuota en la BD
        self.fecha_pago: Optional[datetime] = None
        self.condicion_cuota = condicion_cuota  # condiCuota en la BD (1=pendiente, etc)
        
    def aplicar_pago(self, fecha_pago: date) -> None:
        """Registra el pago de la cuota"""
        self.fecha_pago = fecha_pago
        self.estado = "PAGADO"
        
    def marcar_vencido(self) -> None:
        """Marca la cuota como vencida si corresponde"""
        if self.estado == "PENDIENTE" and date.today() > self.fecha_vencimiento:
            self.estado = "VENCIDO"
            
    def to_dict(self) -> dict:
        """Convierte el detalle a un diccionario"""
        return {
            'id': self.id,  # consec
            'fila': self.fila,
            'credito_id': self.credito_id,  # codCredito
            'inversionista_id': self.inversionista_id,  # codInver
            'cuota': str(self.cuota),
            'capital': str(self.capital),
            'interes': str(self.interes),
            'saldo': str(self.saldo),
            'saldo_cuota': str(self.saldo_cuota) if self.saldo_cuota else None,
            'fecha_vencimiento': self.fecha_vencimiento.isoformat(),  # fechaCuota
            'fecha_pago': self.fecha_pago.isoformat() if self.fecha_pago else None,
            'condicion_cuota': self.condicion_cuota
        }
        
    @classmethod
    def from_dict(cls, data: dict) -> 'DetalleCredito':
        """Crea una instancia de DetalleCredito desde un diccionario"""
        detalle = cls(
            numero_cuota=data['numero_cuota'],
            cuota=Decimal(data['cuota']),
            capital=Decimal(data['capital']),
            interes=Decimal(data['interes']),
            saldo=Decimal(data['saldo']),
            fecha_vencimiento=date.fromisoformat(data['fecha_vencimiento'])
        )
        if data.get('fecha_pago'):
            detalle.fecha_pago = date.fromisoformat(data['fecha_pago'])
        detalle.estado = data['estado']
        return detalle

class Credito:
    def __init__(self, 
                 monto: Decimal,
                 tasa_interes: Decimal,
                 plazo_meses: int,
                 fecha_desembolso: date,
                 fecha_inicio_pago: date,
                 cliente_id: int,
                 estado: int = 0,
                 codeudor1_id: Optional[int] = None,
                 codeudor2_id: Optional[int] = None,
                 cuotas_canceladas: int = 0,
                 asignado: bool = False,
                 num_inversionistas: int = 0,
                 tipo: Optional[int] = None):
        # ID del crédito (consec en la BD)
        self.id: Optional[int] = None
        
        # Información básica del crédito
        self.monto = Decimal(str(monto))
        self.tasa_interes = Decimal(str(tasa_interes))
        self.plazo_meses = plazo_meses
        self.fecha_desembolso = fecha_desembolso  # Fecha cuando se entrega el dinero
        self.fecha_inicio_pago = fecha_inicio_pago  # Fecha cuando inician los pagos
        
        # Información de participantes
        self.deudor_id = cliente_id  # codDeudor en la BD
        self.codeudor1_id = codeudor1_id  # codCodeudor en la BD
        self.codeudor2_id = codeudor2_id  # codCodeudor2 en la BD
        
        # Estado y progreso del crédito
        self.estado = estado  # 0=pendiente, 1=activo, etc
        self.cuotas_canceladas = cuotas_canceladas  # cuotasCancel en la BD
        self.asignado = asignado  # Si ya tiene todos los inversionistas asignados
        self.num_inversionistas = num_inversionistas  # numInver en la BD
        self.tipo = tipo
        
        # Control de cambios
        self.fecha_creacion = datetime.now()  # fechaRegistro en la BD
        self.usuario_creacion = ""  # usuario en la BD
        
        # Validaciones básicas
        self._validar_datos()
        
        # Calcular datos del crédito
        self.cuota_mensual = self.calcular_cuota_mensual()
        self.total_a_pagar = self.calcular_total_a_pagar()
        
    def _validar_datos(self) -> None:
        """Validar los datos del crédito"""
        if self.monto <= Decimal('0'):
            raise ValueError("El monto del crédito debe ser mayor a 0")
        
        if self.tasa_interes <= Decimal('0') or self.tasa_interes > Decimal('100'):
            raise ValueError("La tasa de interés debe estar entre 0 y 100")
            
        if self.plazo_meses <= 0:
            raise ValueError("El plazo debe ser mayor a 0 meses")
            
        if self.fecha_desembolso < date.today():
            raise ValueError("La fecha de desembolso no puede ser anterior a hoy")
            
        if self.fecha_inicio_pago < self.fecha_desembolso:
            raise ValueError("La fecha de inicio de pago no puede ser anterior a la fecha de desembolso")
    
    def calcular_detalle1(self) -> Decimal:
        """
        Calcula la cuota inicial usando la fórmula de amortización
        """
        tasa_mensual = self.tasa_interes / Decimal('100')
        numerador = self.monto * (tasa_mensual * (1 + tasa_mensual) ** self.plazo_meses)
        denominador = ((1 + tasa_mensual) ** self.plazo_meses - 1)
        return numerador / denominador

    def calcular_cuota_mensual(self) -> Decimal:
        """
        Calcular la cuota mensual usando la fórmula de amortización y ajustarla
        al siguiente múltiplo de 1000, ajustando el interés para mantener el equilibrio.
        """
        detalle1 = Decimal(str(self.calcular_detalle1()))
        incremento = Decimal('0.000001')
        tasa_interes = Decimal(str(self.tasa_interes))
        
        # Ajustar la tasa de interés hasta que la cuota sea múltiplo de 1000
        while detalle1.to_integral_value() % 1000 != 0:
            tasa_interes += incremento
            self.tasa_interes = tasa_interes
            detalle1 = self.calcular_detalle1()
        
        return detalle1.to_integral_value()
    
    def calcular_total_a_pagar(self) -> Decimal:
        """Calcular el monto total a pagar durante toda la vida del crédito"""
        return round(self.cuota_mensual * Decimal(str(self.plazo_meses)), 2)
    
    def dias_interes(self) -> int:
        """
        Calcula los días entre fecha_desembolso y fecha_inicio_pago
        Similar al método diaIntereses() en Java
        """
        dias = (self.fecha_inicio_pago - self.fecha_desembolso).days
        if dias > 25:
            dias = 30
        return dias

    def generar_tabla_amortizacion(self, inversionista_id: Optional[int] = None) -> List[DetalleCredito]:
        """
        Generar la tabla de amortización del crédito con cuota fija redondeada a miles
        
        Args:
            inversionista_id: ID del inversionista si se está generando la tabla para un crédito parcial.
                            None si es para el crédito completo.
        """
        tabla = []
        saldo = self.monto
        cuota = self.cuota_mensual
        fecha_vencimiento = self.fecha_inicio_pago

        # Primera cuota (manejo especial de intereses iniciales)
        dias_interes = self.dias_interes()
        tasa_diaria = (self.tasa_interes / Decimal('100')) / Decimal('30')
        interes_inicial = self.monto * tasa_diaria * Decimal(str(dias_interes))
        capital = cuota - (saldo * self.tasa_interes / Decimal('100'))
        saldo = saldo - capital
        cuota_primera = interes_inicial + capital

        # Si la diferencia es menor a 300, usar la cuota normal
        if abs(cuota - cuota_primera) <= Decimal('300'):
            cuota_primera = cuota

        detalle = DetalleCredito(
            numero_cuota=1,
            cuota=cuota_primera,
            capital=capital,
            interes=interes_inicial,
            saldo=saldo,
            fecha_vencimiento=fecha_vencimiento,
            credito_id=self.id if self.id is not None else 0,
            inversionista_id=inversionista_id,
            condicion_cuota=1
        )
        tabla.append(detalle)

        # Resto de las cuotas
        for n in range(2, self.plazo_meses + 1):
            # Actualizar fecha considerando el último día del mes
            fecha_vencimiento = fecha_vencimiento + relativedelta(months=1)
            if fecha_vencimiento.day > (fecha_vencimiento + relativedelta(months=1, day=1) - timedelta(days=1)).day:
                fecha_vencimiento = fecha_vencimiento.replace(
                    day=(fecha_vencimiento + relativedelta(months=1, day=1) - timedelta(days=1)).day
                )

            interes = saldo * self.tasa_interes / Decimal('100')
            capital = cuota - interes
            saldo = saldo - capital

            detalle = DetalleCredito(
                numero_cuota=n,
                cuota=cuota,
                capital=capital,
                interes=interes,
                saldo=saldo,
                fecha_vencimiento=fecha_vencimiento,
                credito_id=self.id if self.id is not None else 0,
                inversionista_id=inversionista_id,
                condicion_cuota=1
            )
            tabla.append(detalle)

        return tabla
    
    def aplicar_pago(self, monto_pago: Decimal, fecha_pago: date) -> dict:
        """
        Aplicar un pago al crédito
        Retorna un diccionario con el desglose del pago
        """
        if self.estado != "ACTIVO":
            raise ValueError("No se pueden aplicar pagos a créditos inactivos")
            
        if monto_pago <= Decimal('0'):
            raise ValueError("El monto del pago debe ser mayor a 0")
        
        # Obtener tabla de amortización actual
        tabla = self.generar_tabla_amortizacion()
        
        # Buscar la siguiente cuota pendiente
        cuota_pendiente = None
        for detalle in tabla:
            if detalle.estado == "PENDIENTE":
                cuota_pendiente = detalle
                break
        
        if not cuota_pendiente:
            raise ValueError("No hay cuotas pendientes para pagar")
            
        if monto_pago < cuota_pendiente.cuota:
            raise ValueError(f"El monto del pago ({monto_pago}) es menor que la cuota requerida ({cuota_pendiente.cuota})")
        
        # Aplicar el pago
        cuota_pendiente.aplicar_pago(fecha_pago)
        
        return {
            'numero_cuota': cuota_pendiente.numero_cuota,
            'fecha_pago': fecha_pago,
            'monto_pagado': monto_pago,
            'estado': 'PROCESADO',
            'detalle': cuota_pendiente.to_dict()
        }
    
    def calcular_saldo_actual(self) -> Decimal:
        """Calcular el saldo actual del crédito"""
        # TODO: Implementar el cálculo del saldo actual
        # Debe considerar los pagos realizados
        pass
    
    def cambiar_estado(self, nuevo_estado: str) -> None:
        """Cambiar el estado del crédito"""
        estados_validos = ["ACTIVO", "CANCELADO", "MORA", "FINALIZADO"]
        
        if nuevo_estado not in estados_validos:
            raise ValueError(f"Estado no válido. Estados permitidos: {estados_validos}")
            
        self.estado = nuevo_estado
        self.fecha_modificacion = datetime.now()
        
    @classmethod
    def simular_credito(cls) -> None:
        """
        Simular un crédito para mostrar cómo funciona el ajuste de cuota
        y tasa de interés
        """
        # Crear un crédito de ejemplo
        monto = Decimal('5000000')  # 5 millones
        tasa_inicial = Decimal('3.0')  # 3% mensual
        plazo = 12  # 12 meses
        fecha_hoy = date.today()
        
        print("=== Simulación de Crédito ===")
        print(f"Monto: ${monto:,.2f}")
        print(f"Tasa inicial: {tasa_inicial}% mensual")
        print(f"Plazo: {plazo} meses")
        print("-" * 50)
        
        # Crear el crédito
        credito = cls(
            monto=monto,
            tasa_interes=tasa_inicial,
            plazo_meses=plazo,
            fecha_desembolso=fecha_hoy,
            fecha_inicio_pago=fecha_hoy + timedelta(days=30),
            cliente_id=1
        )
        
        # Mostrar los cálculos
        cuota_inicial = (monto * (Decimal('0.03') * (1 + Decimal('0.03')) ** plazo) / 
                        ((1 + Decimal('0.03')) ** plazo - 1))
        
        print(f"Cuota calculada inicial: ${cuota_inicial:,.2f}")
        print(f"Cuota ajustada a miles: ${credito.cuota_mensual:,.2f}")
        print(f"Nueva tasa de interés: {credito.tasa_interes:.4f}% mensual")
        print("-" * 50)
        
        # Mostrar la tabla de amortización
        tabla = credito.generar_tabla_amortizacion()
        print("Tabla de Amortización:")
        print("Cuota    Capital      Interés      Saldo")
        print("-" * 50)
        
        for detalle in tabla:
            print(f"{detalle.fila:2d}  "
                  f"${detalle.capital:10,.2f}  "
                  f"${detalle.interes:10,.2f}  "
                  f"${detalle.saldo:10,.2f}")
            
        # Verificar que los números cuadran
        total_pagado = credito.cuota_mensual * plazo
        total_interes = total_pagado - monto
        print("-" * 50)
        print(f"Total a pagar: ${total_pagado:,.2f}")
        print(f"Total intereses: ${total_interes:,.2f}")
        print(f"Tasa Efectiva Anual: {((1 + credito.tasa_interes/100/12)**12 - 1) * 100:.2f}%")
    
    def to_dict(self) -> dict:
        """Convertir el crédito a un diccionario para almacenamiento o serialización"""
        return {
            'id': self.id,  # consec
            'monto': str(self.monto),  # valorCredito
            'tasa_interes': str(self.tasa_interes),  # interes
            'plazo_meses': self.plazo_meses,  # numCuotas
            'cuotas_canceladas': self.cuotas_canceladas,
            'fecha_desembolso': self.fecha_desembolso.isoformat(),
            'fecha_inicio_pago': self.fecha_inicio_pago.isoformat(),
            'deudor_id': self.deudor_id,  # codDeudor
            'codeudor1_id': self.codeudor1_id,  # codCodeudor
            'codeudor2_id': self.codeudor2_id,  # codCodeudor2
            'estado': self.estado,
            'asignado': self.asignado,
            'num_inversionistas': self.num_inversionistas,  # numInver
            'tipo': self.tipo,
            'cuota_mensual': str(self.cuota_mensual),  # valorCuota
            'total_a_pagar': str(self.total_a_pagar),
            'fecha_creacion': self.fecha_creacion.isoformat(),  # fechaRegistro
            'usuario_creacion': self.usuario_creacion  # usuario
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Credito':
        """Crear una instancia de Credito desde un diccionario"""
        credito = cls(
            monto=Decimal(data['monto']),
            tasa_interes=Decimal(data['tasa_interes']),
            plazo_meses=int(data['plazo_meses']),
            fecha_desembolso=date.fromisoformat(data['fecha_desembolso']),
            fecha_inicio_pago=date.fromisoformat(data['fecha_inicio_pago']),
            cliente_id=data['cliente_id'],
            estado=data['estado']
        )
        credito.id = data.get('id')
        credito.fecha_creacion = datetime.fromisoformat(data['fecha_creacion'])
        credito.fecha_modificacion = datetime.fromisoformat(data['fecha_modificacion'])
        return credito