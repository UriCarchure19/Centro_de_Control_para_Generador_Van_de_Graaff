import json
import re
from PyQt5.QtCore import QObject, pyqtSignal
from .conversor_senales import ConversorSenales

class ProcesadorDatos(QObject):
    datos_listos = pyqtSignal(dict)
    # 🟢 NUEVA SEÑAL: Para enviar textos directos a la Consola de Diagnóstico
    log_creado = pyqtSignal(str)

    def __init__(self, ruta_config="config_sensores.json"):
        super().__init__()
        
        # 2. Instanciamos el nuevo conversor matemático
        self.conversor = ConversorSenales()
        
        
        # Cargar la configuración al iniciar
        try:
            with open(ruta_config, 'r') as f:
                self.config = json.load(f)
            self.log_creado.emit("Configuración de sensores cargada exitosamente.")
        except Exception as e:
            self.log_creado.emit(f"Error cargando config.json: {e}")
            self.config = None

    def procesar_cadena(self, cadena):
        """
        Extrae los bloques [E:...] y [M:...] usando Expresiones Regulares.
        Aplica las fórmulas matemáticas del conversor a cada variable.
        """
        try:
            # Busca exactamente el patrón [E:loquesea][M:loquesea]
            match = re.search(r'\[E:(.*?)\]\[M:(.*?)\]', cadena)
            
            if not match:
                return # Si la cadena está incompleta o corrupta, la ignoramos

            # Separamos las comas de cada bloque
            esclavo_str = match.group(1).split(',')
            maestro_str = match.group(2).split(',')

            # Verificamos que traigan la cantidad correcta (13 el Esclavo, 17 el Maestro)
            if len(esclavo_str) < 13 or len(maestro_str) < 17:
                return

            # Convertimos a números
            val_E = [float(p) for p in esclavo_str]
            val_M = [float(p) for p in maestro_str]

            # Obtenemos las listas de nombres desde la configuración cargada
            nombres_ana_E = self.config["esclavo"]["analogicos"]
            nombres_i2c_E = self.config["esclavo"]["i2c"]
            nombres_ana_M = self.config["maestro"]["analogicos"]
            nombres_bmi = self.config["maestro"]["i2c_BMI160"]

            # 3. Construimos el nuevo súper-diccionario estructurado aplicando las fórmulas
            diccionario_final = {
                "esclavo": {
                    # Iteramos por los 8 valores y le pasamos al conversor el NOMBRE y el VALOR
                    "analogicos": [self.conversor.convertir(nombres_ana_E[i], val_E[i]) for i in range(8)],
                    "digital": int(val_E[8]),
                    # Iteramos por las 4 botellas (índices 9 al 12 en tu trama)
                    "presiones": [self.conversor.convertir(nombres_i2c_E[i], val_E[9+i]) for i in range(4)]
                },
                "maestro": {
                    # Iteramos por los 8 valores analógicos del maestro
                    "analogicos": [self.conversor.convertir(nombres_ana_M[i], val_M[i]) for i in range(8)],
                    "digital": int(val_M[8]),
                    # Pasamos temperatura y humedad directos con su nombre fijo
                    "temperatura": self.conversor.convertir("Temperatura", val_M[9]),
                    "humedad": self.conversor.convertir("Humedad", val_M[10]),
                    #  Procesamos los 6 datos del BMI160 (índices del 11 al 16)
                    "bmi160": [self.conversor.convertir(nombres_bmi[i], val_M[11+i]) for i in range(6)]
                },
                "raw_string": cadena
            }

            self.datos_listos.emit(diccionario_final)
            

        except Exception as e:
            #pass # Ignoramos errores de conversión para no saturar la consola con cadenas rotas
            self.log_creado.emit(f"❌ Error en procesar_cadena: {e}") # <-- Cambia el pass por esto temporalmente