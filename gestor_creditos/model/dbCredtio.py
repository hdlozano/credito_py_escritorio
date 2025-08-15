from typing import List, Tuple, Optional
from datetime import datetime
from mysql.connector import Error
from gestor_creditos.model.credito import Credito, DetalleCredito
from gestor_creditos.model.logger_config import LoggerManager, LogCategory
from gestor_creditos.controller.database import  DatabaseConnection as Database

class DbCredito:
    def __init__(self):
        """Inicializa la conexión a la base de datos y el logger"""
        self.db = Database()
        self.logger = LoggerManager.get_logger(LogCategory.DATABASE)

    def crear_credito(self, credito: Credito, usuario_registro: str) -> Tuple[bool, str, Optional[int]]:
        """
        Crea un nuevo crédito en la base de datos.
        
        Args:
            credito: Objeto Credito con la información del crédito
            usuario_registro: Usuario que registra el crédito
            
        Returns:
            Tuple[bool, str, Optional[int]]: (éxito, mensaje, ID del crédito creado)
        """
        try:
            # Insertar en la tabla credito
            query = """
                INSERT INTO credito (
                    codDeudor, codCodeudor, codCodeudor2, fechaDesembolso,
                    fechaInicialPago, valorCredito, numCuotas, interes,
                    valorCuota, estado, usuario
                ) VALUES (
                    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
                )
            """
            valores = (
                credito.deudor_id,
                credito.codeudor1_id,
                credito.codeudor2_id,
                credito.fecha_desembolso,
                credito.fecha_inicio_pago,
                int(credito.monto),
                credito.plazo_meses,
                float(credito.tasa_interes),
                int(credito.cuota_mensual),
                credito.estado,
                usuario_registro
            )
            
            credito_id = self.db.execute_insert(query, valores)
            
            if not credito_id:
                return False, "Error al insertar el crédito", None
            
            # Generar y guardar tabla de amortización
            tabla_amortizacion = credito.generar_tabla_amortizacion()
            self._guardar_detalle_credito(credito_id, tabla_amortizacion)
            
            self.logger.info(f"Crédito creado exitosamente. ID: {credito_id}")
            return True, "Crédito creado exitosamente", credito_id
            
        except Error as e:
            self.logger.error(f"Error al crear crédito: {str(e)}")
            return False, f"Error al crear crédito: {str(e)}", None

    def _guardar_detalle_credito(self, credito_id: int, detalles: List[DetalleCredito]) -> bool:
        """
        Guarda los detalles del crédito en la tabla detallecredito.
        
        Args:
            credito_id: ID del crédito
            detalles: Lista de objetos DetalleCredito
        """
        try:
            query = """
                INSERT INTO detallecredito (
                    fila, codCredito, fechaCuota, cuota,
                    interes, capital, saldo, condiCuota
                ) VALUES (
                    %s, %s, %s, %s, %s, %s, %s, %s
                )
            """
            
            valores = [
                (
                    detalle.fila,
                    credito_id,
                    detalle.fecha_vencimiento,
                    int(detalle.cuota),
                    int(detalle.interes),
                    int(detalle.capital),
                    int(detalle.saldo),
                    detalle.condicion_cuota
                )
                for detalle in detalles
            ]
            
            self.db.execute_many(query, valores)
            return True
            
        except Error as e:
            self.logger.error(f"Error al guardar detalles del crédito: {str(e)}")
            return False

    def obtener_creditos_cliente(self, cliente_id: int) -> List[Credito]:
        """
        Obtiene todos los créditos de un cliente.
        
        Args:
            cliente_id: ID del cliente
            
        Returns:
            List[Credito]: Lista de créditos del cliente
        """
        try:
            query = """
                SELECT * FROM credito 
                WHERE codDeudor = %s 
                ORDER BY fechaDesembolso DESC
            """
            
            resultados = self.db.fetch_all(query, (cliente_id,))
            creditos = []
            
            for row in resultados:
                credito = Credito(
                    monto=row['valorCredito'],
                    tasa_interes=row['interes'],
                    plazo_meses=row['numCuotas'],
                    fecha_desembolso=row['fechaDesembolso'],
                    fecha_inicio_pago=row['fechaInicialPago'],
                    cliente_id=row['codDeudor'],
                    estado=row['estado'],
                    codeudor1_id=row['codCodeudor'],
                    codeudor2_id=row['codCodeudor2'],
                    cuotas_canceladas=row['cuotasCancel'],
                    asignado=bool(row['asignado']),
                    num_inversionistas=row['numInver'] if row['numInver'] else 0,
                    tipo=row['tipo']
                )
                credito.id = row['consec']
                credito.usuario_creacion = row['usuario']
                creditos.append(credito)
                
            return creditos
            
        except Error as e:
            self.logger.error(f"Error al obtener créditos del cliente: {str(e)}")
            return []

    def obtener_detalle_credito(self, credito_id: int) -> List[DetalleCredito]:
        """
        Obtiene el detalle de un crédito específico.
        
        Args:
            credito_id: ID del crédito
            
        Returns:
            List[DetalleCredito]: Lista de detalles del crédito
        """
        try:
            query = """
                SELECT * FROM detallecredito 
                WHERE codCredito = %s 
                ORDER BY fila
            """
            
            resultados = self.db.fetch_all(query, (credito_id,))
            detalles = []
            
            for row in resultados:
                detalle = DetalleCredito(
                    numero_cuota=row['fila'],
                    cuota=row['cuota'],
                    capital=row['capital'],
                    interes=row['interes'],
                    saldo=row['saldo'],
                    fecha_vencimiento=row['fechaCuota'],
                    credito_id=row['codCredito'],
                    condicion_cuota=row['condiCuota']
                )
                detalle.id = row['consec']
                detalle.fecha_pago = row['fechaPago']
                detalle.saldo_cuota = row['saldocuota']
                detalles.append(detalle)
                
            return detalles
            
        except Error as e:
            self.logger.error(f"Error al obtener detalle del crédito: {str(e)}")
            return []

    def actualizar_estado_credito(self, credito_id: int, nuevo_estado: int) -> bool:
        """
        Actualiza el estado de un crédito.
        
        Args:
            credito_id: ID del crédito
            nuevo_estado: Nuevo estado del crédito
            
        Returns:
            bool: True si la actualización fue exitosa
        """
        try:
            query = "UPDATE credito SET estado = %s WHERE consec = %s"
            self.db.execute_update(query, (nuevo_estado, credito_id))
            return True
        except Error as e:
            self.logger.error(f"Error al actualizar estado del crédito: {str(e)}")
            return False

    def registrar_pago(self, detalle_id: int, fecha_pago: datetime, saldo_cuota: int = 0) -> bool:
        """
        Registra el pago de una cuota.
        
        Args:
            detalle_id: ID del detalle del crédito
            fecha_pago: Fecha del pago
            saldo_cuota: Saldo pendiente de la cuota (si es pago parcial)
            
        Returns:
            bool: True si el registro fue exitoso
        """
        try:
            query = """
                UPDATE detallecredito 
                SET fechaPago = %s, 
                    saldocuota = %s,
                    condiCuota = CASE 
                        WHEN %s = 0 THEN 2  -- Pagado completo
                        ELSE 3              -- Pago parcial
                    END
                WHERE consec = %s
            """
            self.db.execute_update(query, (fecha_pago, saldo_cuota, saldo_cuota, detalle_id))
            return True
        except Error as e:
            self.logger.error(f"Error al registrar pago: {str(e)}")
            return False
