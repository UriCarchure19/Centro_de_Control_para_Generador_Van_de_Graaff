import json
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QGroupBox
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

class PanelEstado(QWidget):
    def __init__(self, ruta_config="config_sensores.json"):
        super().__init__()
        self.layout_principal = QVBoxLayout(self)
        
        # 1. Cargar nombres reales desde el JSON
        try:
            with open(ruta_config, 'r') as f:
                self.config = json.load(f)
        except Exception as e:
            print(f"Error cargando UI config: {e}")
            self.config = {"esclavo": {"analogicos": ["A0"]*8, "i2c": ["P0"]*4}, "maestro": {"analogicos": ["A0"]*8, "dht": ["T", "H"]}}

        # Título General
        titulo = QLabel("MONITOR DE VARIABLES - ESTADO EN VIVO")
        titulo.setFont(QFont("Arial", 14, QFont.Bold))
        titulo.setAlignment(Qt.AlignCenter)
        self.layout_principal.addWidget(titulo)

        # --- SECCIÓN NODO A (ESCLAVO) ---
        grupo_esclavo = QGroupBox("NODO A (Plato Intermedio - Esclavo)")
        grupo_esclavo.setStyleSheet("QGroupBox { font-weight: bold; border: 1px solid cyan; margin-top: 10px; }")
        grid_esclavo = QGridLayout()
        self.labels_presion = []
        self.labels_analog_e = []

        # Presiones (I2C)
        for i in range(4):
            nombre = self.config["esclavo"]["i2c"][i]
            lbl_tit = QLabel(f"{nombre}:")
            lbl_val = QLabel("0.00")
            lbl_val.setStyleSheet("color: cyan; background-color: black; font-size: 14pt; font-family: monospace; border: 1px solid gray;")
            lbl_val.setAlignment(Qt.AlignCenter)
            grid_esclavo.addWidget(lbl_tit, i, 0)
            grid_esclavo.addWidget(lbl_val, i, 1)
            self.labels_presion.append(lbl_val)

        # Analógicos Esclavo (Mostraremos los primeros 4 por espacio: LENS, Variac, Arc Supp, MAGNET)
        for i in range(4):
            nombre = self.config["esclavo"]["analogicos"][i]
            lbl_tit = QLabel(f"{nombre}:")
            lbl_val = QLabel("0.000 V")
            lbl_val.setStyleSheet("color: lime; background-color: black; font-size: 14pt; font-family: monospace;")
            lbl_val.setAlignment(Qt.AlignCenter)
            grid_esclavo.addWidget(lbl_tit, i, 2)
            grid_esclavo.addWidget(lbl_val, i, 3)
            self.labels_analog_e.append(lbl_val)
            
        grupo_esclavo.setLayout(grid_esclavo)
        self.layout_principal.addWidget(grupo_esclavo)

        # --- SECCIÓN NODO B (MAESTRO) ---
        grupo_maestro = QGroupBox("NODO B (Control Principal - Maestro)")
        grupo_maestro.setStyleSheet("QGroupBox { font-weight: bold; border: 1px solid magenta; margin-top: 10px; }")
        grid_maestro = QGridLayout()
        self.labels_analog_m = []
        
        # Analógicos Maestro (Mostramos los primeros 3: X-field, Focus, Extractor)
        for i in range(3):
            nombre = self.config["maestro"]["analogicos"][i]
            lbl_tit = QLabel(f"{nombre}:")
            lbl_val = QLabel("0.000 V")
            lbl_val.setStyleSheet("color: #ffaa00; background-color: black; font-size: 14pt; font-family: monospace;")
            lbl_val.setAlignment(Qt.AlignCenter)
            grid_maestro.addWidget(lbl_tit, i, 0)
            grid_maestro.addWidget(lbl_val, i, 1)
            self.labels_analog_m.append(lbl_val)

        # DHT22
        grid_maestro.addWidget(QLabel("Temperatura:"), 0, 2)
        self.lbl_temp = QLabel("0.0 °C")
        self.lbl_temp.setStyleSheet("color: white; background-color: black; font-size: 14pt;")
        self.lbl_temp.setAlignment(Qt.AlignCenter)
        grid_maestro.addWidget(self.lbl_temp, 0, 3)

        grid_maestro.addWidget(QLabel("Humedad:"), 1, 2)
        self.lbl_hum = QLabel("0.0 %")
        self.lbl_hum.setStyleSheet("color: white; background-color: black; font-size: 14pt;")
        self.lbl_hum.setAlignment(Qt.AlignCenter)
        grid_maestro.addWidget(self.lbl_hum, 1, 3)

        grupo_maestro.setLayout(grid_maestro)
        self.layout_principal.addWidget(grupo_maestro)

        # --- LED DE ALARMA ---
        self.status_led = QLabel("SISTEMA OK")
        self.status_led.setStyleSheet("background-color: green; color: white; font-weight: bold; border-radius: 5px;")
        self.status_led.setFixedHeight(40)
        self.status_led.setAlignment(Qt.AlignCenter)
        self.layout_principal.addWidget(self.status_led)

    def actualizar_datos(self, datos_dict):
        """Actualiza la pantalla navegando por el nuevo diccionario estructurado"""
        # 1. Actualizar Esclavo (Presiones)
        for i, val in enumerate(datos_dict["esclavo"]["presiones"]):
            if i < len(self.labels_presion):
                if val < 0:
                    self.labels_presion[i].setText("ERR")
                    self.labels_presion[i].setStyleSheet("color: red; background-color: black; font-size: 14pt;")
                else:
                    self.labels_presion[i].setText(f"{val:.2f}")
                    self.labels_presion[i].setStyleSheet("color: cyan; background-color: black; font-size: 14pt;")

        # 2. Actualizar Esclavo (Analógicos LENS, Variac, etc.)
        for i, val in enumerate(datos_dict["esclavo"]["analogicos"][:4]):
            self.labels_analog_e[i].setText(f"{val:.3f} V")

        # 3. Actualizar Maestro (X-field, Focus, Extractor)
        for i, val in enumerate(datos_dict["maestro"]["analogicos"][:3]):
            self.labels_analog_m[i].setText(f"{val:.3f} V")

        # 4. Actualizar DHT22
        self.lbl_temp.setText(f"{datos_dict['maestro']['temperatura']:.1f} °C")
        self.lbl_hum.setText(f"{datos_dict['maestro']['humedad']:.1f} %")

    def mostrar_alarma(self, nivel, mensaje):
        self.status_led.setText(f"ALERTA: {nivel}")
        self.status_led.setStyleSheet("background-color: red; color: white; font-weight: bold;")

    def limpiar_alarma(self):
        self.status_led.setText("SISTEMA OK")
        self.status_led.setStyleSheet("background-color: green; color: white; font-weight: bold;")