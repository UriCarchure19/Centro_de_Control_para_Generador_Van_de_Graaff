class ConversorSenales:
    """
    Clase encargada de aplicar las ecuaciones de calibración o curvas de transferencia.
    Transforma voltajes crudos (0-5V) o lecturas directas en unidades reales.
    """
    def __init__(self):
        # Diccionario de funciones matemáticas (lambdas)
        # Formato: "Nombre_de_la_senal": lambda v: ecuacion_matematica
        self.formulas = {
            # === NODO A: PLATO SUPERIOR (ESCLAVO) ===
            # Definimos la presión máxima de tu sensor
            # Fórmula real NPI-19: (Cuentas - Cuentas_Min) / (Cuentas_Max - Cuentas_Min) * P_MAX = 300.0 
            "Botella 1": lambda v: v if v < 0 else ((v - 1638.0) / (14746.0 - 1638.0)) * 300.0 ,
            "Botella 2": lambda v: v if v < 0 else ((v - 1638.0) / (14746.0 - 1638.0)) * 300.0 ,
            "Botella 3": lambda v: v if v < 0 else ((v - 1638.0) / (14746.0 - 1638.0)) * 300.0 ,
            "Botella 4": lambda v: v if v < 0 else ((v - 1638.0) / (14746.0 - 1638.0)) * 300.0 ,
            
            # Señales analógicas del Esclavo (Calibraciones típicas de ejemplo)
            "LENS": lambda v: v * 2.0,                  # Ej: Escala 0-5V -> 0-10 kV (atenuado)
            "Variac Termovalvula": lambda v: v * 24.0,   # Ej: Escala 0-5V -> 0-120 Vca
            "Arc Supp": lambda v: v * 1.0,               # Directo en Voltios por ahora
            "MAGNET": lambda v: v * 10.0,                # Ej: Escala 0-5V -> 0-50 A
            "Valvula De Gas": lambda v: v*20/3,
            "E_Analogico 5": lambda v: v,
            "Corriente de Ionizacion": lambda v: v * 1.5,# Ej: Escala de corriente
            "E_Analogico 7": lambda v: v,
            "Botella_Estado": lambda v: v,



            # === NODO B: PLATO INTERMEDIO (MAESTRO) ===
            # Sensores climáticos
            "Temperatura": lambda v: v, # Si el DHT ya manda grados directos desde Arduino, se deja pasar igual
            "Humedad": lambda v: v,     # Si el DHT ya manda el % directo, se deja pasar igual
            
            # Señales analógicas del Maestro
            "X-filed": lambda v: v * 3.0,
            "Focus": lambda v: v * 5.0,
            "Extractor": lambda v: v * 2.5,
            "M_Analogico 3": lambda v: v,
            "M_Analogico 4": lambda v: v,
            "M_Analogico 5": lambda v: v,
            "M_Analogico 6": lambda v: v,
            "M_Analogico 7": lambda v: v, 
            # =========================================================
            # SENSOR INERCIAL BMI160
            # =========================================================
            # Giroscopio: Escala +- 125 °/s (Sensibilidad: 262.144 LSB/°/s)
            "GyrX": lambda v: v / 262.144,
            "GyrY": lambda v: v / 262.144,
            "GyrZ": lambda v: v / 262.144,
            
            # Acelerómetro: Escala +- 2g (Sensibilidad: 16384 LSB/g)
            "AccX": lambda v: v / 16384.0,
            "AccY": lambda v: v / 16384.0,
            "AccZ": lambda v: v / 16384.0
        }

    def convertir(self, nombre_senal, valor_crudo):
        """
        Busca la fórmula correspondiente para la señal especificada.
        Si no existe una fórmula explícita, retorna el valor sin modificar.
        """
        try:
            if nombre_senal in self.formulas:
                return self.formulas[nombre_senal](valor_crudo)
            return valor_crudo
        except Exception as e:
            print(f"⚠️ Error al aplicar fórmula en '{nombre_senal}' con valor {valor_crudo}: {e}")
            return -1.0  # Retorna un valor bandera de error matemático