import serial.tools.list_ports
from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QComboBox, QPushButton, QMessageBox
from PyQt5.QtCore import Qt

class VentanaArranque(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("⚙️ Inicialización SCADA")
        self.setFixedSize(400, 200)
        self.setStyleSheet("background-color: #2e2e2e; color: white; font-size: 12pt;")
        
        self.puerto_seleccionado = None
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # Etiqueta
        lbl_info = QLabel("Seleccione el puerto del Arduino (RECEPTOR):")
        lbl_info.setStyleSheet("font-weight: bold;")
        layout.addWidget(lbl_info)
        
        # Menú desplegable para los puertos
        self.combo_puertos = QComboBox()
        self.combo_puertos.setStyleSheet("background-color: #444; padding: 5px;")
        layout.addWidget(self.combo_puertos)
        
        # Botón para refrescar puertos
        btn_refrescar = QPushButton("🔄 Actualizar Lista de Puertos")
        btn_refrescar.setStyleSheet("background-color: #555; padding: 8px;")
        btn_refrescar.clicked.connect(self.escanear_puertos)
        layout.addWidget(btn_refrescar)
        
        # Botón para conectar
        btn_conectar = QPushButton("🚀 INICIAR SCADA")
        btn_conectar.setStyleSheet("background-color: #00aa00; font-weight: bold; padding: 10px;")
        btn_conectar.clicked.connect(self.conectar)
        layout.addWidget(btn_conectar)
        
        # Escanear puertos al abrir
        self.escanear_puertos()

    def escanear_puertos(self):
        """Busca puertos seriales disponibles y los añade al ComboBox"""
        self.combo_puertos.clear()
        puertos = serial.tools.list_ports.comports()
        
        if not puertos:
            self.combo_puertos.addItem("Ningún puerto detectado...")
        else:
            for puerto in puertos:
                # Muestra el nombre corto (ej. /dev/ttyUSB0) y su descripción
                self.combo_puertos.addItem(f"{puerto.device} - {puerto.description}", puerto.device)

    def conectar(self):
        """Guarda el puerto seleccionado y cierra el diálogo con éxito"""
        if self.combo_puertos.count() == 0 or "Ningún" in self.combo_puertos.currentText():
            QMessageBox.warning(self, "Error", "No hay puertos válidos seleccionados.")
            return
            
        # Obtenemos el "UserData" que guardamos (el puerto.device real)
        self.puerto_seleccionado = self.combo_puertos.currentData()
        self.accept() # Cierra el diálogo y retorna Accepted