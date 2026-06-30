from PyQt5.QtWidgets import QMainWindow
from PyQt5.QtCore import Qt

from .vistas_nodos import VistaEsclavo, VistaMaestro
from logica.monitor_alarmas import MonitorAlarmas

class VentanaPrincipal(QMainWindow):
    def __init__(self, config):
        super().__init__()
        self.config = config # Guardamos la configuración que nos pasa main.py
        
        # --- Configuración VENTANA 1 (NODO A) ---
        self.setWindowTitle("⚡ NODO A: PLATO SUPERIOR (Esclavo) - Monitor 1")
        self.setGeometry(50, 50, 1200, 800) 
        self.setStyleSheet("background-color: #2e2e2e; color: white;")

        # =========================================================================
        # --- 1. Inicialización de Componentes VISUALES / ALARMAS ---
        # =========================================================================
        # Solo conservamos el monitor de alarmas, el resto lo maneja main.py
        self.monitor = MonitorAlarmas()

        # =========================================================================
        # --- 2. Construcción de Vistas y MULTI-MONITOR ---
        # =========================================================================
        self.vista_esclavo = VistaEsclavo(self.config)
        self.setCentralWidget(self.vista_esclavo)

        self.ventana_maestro = QMainWindow()
        self.ventana_maestro.setWindowTitle("⚙️ NODO B: PLATO INTERMEDIO (Maestro) - Monitor 2")
        self.ventana_maestro.setGeometry(1300, 50, 1200, 800) 
        self.ventana_maestro.setStyleSheet("background-color: #2e2e2e; color: white;")
        
        self.vista_maestro = VistaMaestro(self.config)
        self.ventana_maestro.setCentralWidget(self.vista_maestro)
        self.ventana_maestro.show() 

        # =========================================================================
        # --- 3. Conexión de Alarmas a la Consola ---
        # =========================================================================
        self.monitor.alarma_disparada.connect(lambda niv, msg: self.vista_esclavo.consola.log(f"ALARMA {niv}: {msg}", "ERROR"))
        self.monitor.estado_normal.connect(lambda: self.vista_esclavo.consola.log("Sistema volvió a condiciones normales.", "INFO"))

        self.vista_esclavo.consola.log("Inicializando entorno Multi-Monitor...")
        self.vista_esclavo.consola.log("Sistema SCADA en línea. Esperando datos...", "INFO")

    # =========================================================================
    # --- 🟢 NUEVO: FUNCIONES PUENTE PARA QUE MAIN.PY SE COMUNIQUE ---
    # =========================================================================
    def actualizar_datos(self, datos_dict):
        """Recibe los datos procesados desde main.py y los reparte a todos los módulos visuales."""
        self.vista_esclavo.actualizar(datos_dict["esclavo"])
        self.vista_maestro.actualizar(datos_dict["maestro"])
        self.monitor.revisar_datos(datos_dict)

    def log_error(self, mensaje):
        """Permite que el lector serial en main.py reporte errores en la consola."""
        self.vista_esclavo.consola.log(mensaje, "ERROR")

    def closeEvent(self, event):
        """Si cierras la Ventana 1, cerramos el Monitor 2."""
        self.vista_esclavo.consola.log("Apagando sistema...", "WARNING")
        self.ventana_maestro.close() 
        event.accept()