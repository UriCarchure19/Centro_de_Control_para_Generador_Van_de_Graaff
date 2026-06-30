import json
from PyQt5.QtCore import QObject, pyqtSignal

class MonitorAlarmas(QObject):
    alarma_disparada = pyqtSignal(str, str)
    estado_normal = pyqtSignal()

    def __init__(self, ruta_interlocks="config_interlocks.json"):
        super().__init__()
        self.hay_alarma_activa = False
        self.ultimo_mensaje_error = ""
        
        # 🟢 1. Cargar la configuración dinámica desde el JSON
        try:
            with open(ruta_interlocks, 'r', encoding='utf-8') as f:
                self.limites = json.load(f)
        except Exception as e:
            print(f"Error cargando archivo de interlocks: {e}")
            self.limites = {}

        # 🟢 2. Mapeo de índices a nombres (para que coincidan con las llaves de tu JSON)
        self.nombres_E_ana = [
            "LENS", "Variac Termovalvula", "Arc Supp", "MAGNET", 
            "E_Analogico 4", "E_Analogico 5", "Corriente de Ionizacion", "E_Analogico 7"
        ]
        self.nombres_M_ana = [
            "X-filed", "Focus", "Extractor", "M_Analogico 3", 
            "M_Analogico 4", "M_Analogico 5", "M_Analogico 6", "M_Analogico 7"
        ]

    def obtener_limite_critico(self, nombre_sensor):
        """Busca el Límite Rojo (índice 1) en el JSON. Si no existe, usa el default."""
        if nombre_sensor in self.limites:
            return self.limites[nombre_sensor][1] # [0] es Warning, [1] es Crítico
        return self.limites.get("default", [2.5, 3.0])[1]

    def revisar_datos(self, datos_dict):
        errores = []

        # =====================================================================
        # 1. Revisar Presiones (Sensores NPI-19 del Esclavo)
        # =====================================================================
        for i, p in enumerate(datos_dict["esclavo"]["presiones"]):
            nombre = f"Botella {i+1}"
            if p == -1.0:
                errores.append(f"{nombre}: Fallo interno de hardware.")
            elif p == -2.0:
                errores.append(f"{nombre}: Error de comunicación (Desconectado).")
            else:
                # Obtenemos el límite de forma dinámica
                limite_max = self.obtener_limite_critico(nombre)
                if p > limite_max:
                    errores.append(f"{nombre}: Presión EXCESIVA ({p} PSI). Límite: {limite_max}")

        # =====================================================================
        # 2. Revisar Analógicos
        # =====================================================================
        # 🔴 Analógicos del ESCLAVO
        for i, v in enumerate(datos_dict["esclavo"]["analogicos"]):
            nombre = self.nombres_E_ana[i]
            limite_max = self.obtener_limite_critico(nombre)
            if v > limite_max:
                errores.append(f"Esclavo [{nombre}]: Valor crítico ({v}). Límite: {limite_max}")

        # 🔵 Analógicos del MAESTRO
        for i, v in enumerate(datos_dict["maestro"]["analogicos"]):
            nombre = self.nombres_M_ana[i]
            limite_max = self.obtener_limite_critico(nombre)
            if v > limite_max:
                errores.append(f"Maestro [{nombre}]: Valor crítico ({v}). Límite: {limite_max}")

        # =====================================================================
        # 3. Lógica de disparo de señales (Anti-Spam)
        # =====================================================================
        if errores:
            self.hay_alarma_activa = True
            mensaje_completo = "\n".join(errores)
            
            if mensaje_completo != self.ultimo_mensaje_error:
                self.alarma_disparada.emit("CRÍTICO", mensaje_completo)
                self.ultimo_mensaje_error = mensaje_completo
                
        else:
            if self.hay_alarma_activa:
                self.hay_alarma_activa = False
                self.ultimo_mensaje_error = ""
                self.estado_normal.emit()