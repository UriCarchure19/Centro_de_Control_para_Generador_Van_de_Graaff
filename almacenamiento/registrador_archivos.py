import csv
import os
from datetime import datetime

class RegistradorArchivos:
    def __init__(self, carpeta_base="datos_guardados"):
        self.carpeta_base = carpeta_base
        self.archivo_actual = None
        self.grabando = False  # Interruptor general de guardado
        
        # Crear la carpeta si no existe
        if not os.path.exists(self.carpeta_base):
            os.makedirs(self.carpeta_base)

    def iniciar_nuevo_registro(self):
        """Crea un nuevo archivo CSV con la fecha y hora actual y activa la grabación."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre_archivo = f"log_vandeGraaff_{timestamp}.csv"
        self.archivo_actual = os.path.join(self.carpeta_base, nombre_archivo)
        
        # 🟢 NUEVOS HEADERS: Adaptados a tu arquitectura Maestro/Esclavo
        headers = ["Timestamp"]
        headers += [f"Presion_B{i+1}_PSI" for i in range(4)]
        headers += [f"Esclavo_Ana_{i}" for i in range(8)]
        headers += [f"Maestro_Ana_{i}" for i in range(8)]
        # 🟢  Columnas para Clima y el BMI160
        headers += ["Temperatura_C", "Humedad_%"]
        headers += ["GyrX", "GyrY", "GyrZ", "AccX", "AccY", "AccZ"]
        
        with open(self.archivo_actual, mode='w', newline='') as f:
            escritor = csv.writer(f)
            escritor.writerow(headers)
        
        self.grabando = True  
        print(f"Registro iniciado: {self.archivo_actual}")

    def detener_registro(self):
        """Apaga el interruptor para dejar de escribir en el disco."""
        self.grabando = False
        print(f"Registro detenido. Archivo finalizado: {self.archivo_actual}")
        self.archivo_actual = None

    def guardar_fila(self, datos_dict):
        """Recibe el diccionario anidado y lo escribe en el disco SOLO si está grabando."""
        if not self.grabando:
            return

        try:
            # 🟢 EXTRACCIÓN CORRECTA: Navegamos por el diccionario anidado
            esclavo = datos_dict.get("esclavo", {})
            maestro = datos_dict.get("maestro", {})
            
            fila = [datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]] 
            
            # Agregamos los datos en el mismo orden que los headers
            fila.extend(esclavo.get("presiones", [0.0] * 4))
            fila.extend(esclavo.get("analogicos", [0.0] * 8))
            fila.extend(maestro.get("analogicos", [0.0] * 8))

            # 🟢 Guardamos Temperatura, Humedad y los 6 valores del BMI160
            fila.append(maestro.get("temperatura", 0.0))
            fila.append(maestro.get("humedad", 0.0))
            fila.extend(maestro.get("bmi160", [0.0] * 6))

            with open(self.archivo_actual, mode='a', newline='') as f:
                escritor = csv.writer(f)
                escritor.writerow(fila)
                
        except Exception as e:
            print(f"Error al escribir en disco: {e}")