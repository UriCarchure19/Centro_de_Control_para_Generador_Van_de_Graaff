import serial
import time
from PyQt5.QtCore import QThread, pyqtSignal

class LectorSerial(QThread):
    datos_recibidos = pyqtSignal(str)   
    error_conexion = pyqtSignal(str)    

    def __init__(self, puerto='/dev/ttyACM0', baudrate=115200):
        super().__init__()
        self.puerto = puerto
        self.baudrate = baudrate
        self.corriendo = True
        self.pausado = False  # 🟢  Bandera de control de flujo
        self.conexion = None

    def run(self):
        try:
            self.conexion = serial.Serial(self.puerto, self.baudrate, timeout=1)
            time.sleep(2) 
            
            while self.corriendo:
                if self.conexion and self.conexion.in_waiting > 0:
                    linea_cruda = self.conexion.readline().decode('utf-8', errors='ignore').strip()
                    
                    # 🟢 MODIFICACIÓN: Solo emite si NO está pausado el SCADA
                    if linea_cruda and not self.pausado:
                        self.datos_recibidos.emit(linea_cruda)
                        
        except serial.SerialException as e:
            self.error_conexion.emit(f"Error de puerto serie: {str(e)}")
            
        finally:
            if self.conexion and self.conexion.is_open:
                self.conexion.close()

    # 🟢  MÉTODOS CONTROLADOS POR LOS BOTONES
    def pausar(self):
        self.pausado = True

    def reanudar(self):
        self.pausado = False

    def detener(self):
        self.corriendo = False
        self.wait()