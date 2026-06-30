import json
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QGroupBox, QLabel, QPushButton, QFrame
from PyQt5.QtCore import Qt
from PyQt5.QtCore import Qt, pyqtSignal
from .modulo_sensor import ModuloSensor
from .consola_diagnostico import ConsolaDiagnostico


class VistaEsclavo(QWidget):
    """VENTANA 1: Plato Superior (Esclavo)"""

    # 🟢 1. DEFINIMOS LAS TUBERÍAS HACIA MAIN.PY
    senal_cmd_iniciar = pyqtSignal()
    senal_cmd_pausa = pyqtSignal()
    senal_cmd_detener = pyqtSignal()
    senal_cmd_iniciar_csv = pyqtSignal()
    senal_cmd_detener_csv = pyqtSignal()



    def __init__(self, config):
        super().__init__()
        layout_principal = QHBoxLayout(self)

        # 1. CARGAMOS EL JSON AL INICIO PARA USARLO EN TODA LA CLASE
        try:
            with open("config_interlocks.json", 'r') as f:
                self.interlocks = json.load(f)
        except Exception:
            self.interlocks = {}

        self.nombres_botellas = config["esclavo"]["i2c"]

        # ==========================================
        # PANEL IZQUIERDO: Valores Digitales y Consola
        # ==========================================
        panel_izquierdo = QWidget()
        panel_izquierdo.setFixedWidth(380) 
        layout_izq = QVBoxLayout(panel_izquierdo)
        layout_izq.setContentsMargins(0, 0, 15, 0)
        layout_izq.setSpacing(20)

        # 1. Grupo de Botellas (Estilo Lista)
        grupo_botellas = QGroupBox("ESTADO DE BOTELLAS (NODO A)")
        grupo_botellas.setStyleSheet("""
            QGroupBox { 
                font-weight: bold; font-size: 12pt; color: white;
                border: 2px solid cyan; border-radius: 8px; margin-top: 15px; 
            }
            QGroupBox::title { subcontrol-origin: margin; left: 15px; padding: 0 5px; }
        """)
        
        grid_botellas = QGridLayout()
        grid_botellas.setContentsMargins(15, 25, 15, 15)
        grid_botellas.setVerticalSpacing(15)
        self.labels_presion = []
        
        for i in range(4):
            nombre = self.nombres_botellas[i]
            lbl_tit = QLabel(f"{nombre}:")
            lbl_tit.setStyleSheet("color: white; font-size: 12pt; font-weight: bold;")
            
            lbl_val = QLabel("0.00")
            lbl_val.setStyleSheet("""
                color: cyan; background-color: black; 
                font-size: 16pt; font-family: monospace; font-weight: bold;
                border: 1px solid gray; padding: 8px; border-radius: 4px;
            """)
            lbl_val.setAlignment(Qt.AlignCenter)
            
            grid_botellas.addWidget(lbl_tit, i, 0)
            grid_botellas.addWidget(lbl_val, i, 1)
            self.labels_presion.append(lbl_val)
            
        grupo_botellas.setLayout(grid_botellas)
        layout_izq.addWidget(grupo_botellas)

        # =====================================================================
        # 🟢  RECUADRO INDICADOR DE BOTELLA ACTIVA
        # =====================================================================
        self.lbl_botella_activa = QLabel("ACTIVO: NINGUNA")
        self.lbl_botella_activa.setAlignment(Qt.AlignCenter)
        # Guardamos en memoria el estado actual (Iniciamos en None para forzar la primera escritura)
        self.ultimo_estado_botella = None
        self.lbl_botella_activa.setStyleSheet("""
            QLabel {
                color: #00FFFF; /* Inicialmente Cyan */
                font-weight: bold;
                font-size: 13pt;
                font-family: Arial;
                border: 2px solid #ffaa00; /* Borde naranja haciendo juego con control */
                border-radius: 6px;
                padding: 10px;
                background-color: black;
                margin-top: 5px;
                margin-bottom: 5px;
            }
        """)
        layout_izq.addWidget(self.lbl_botella_activa)
        # =====================================================================

        
        # ==========================================
        # NUEVO: PANEL DE CONTROL (BOTONES)
        # ==========================================
        grupo_control = QGroupBox("CONTROL DE OPERACIÓN")
        grupo_control.setStyleSheet("""
            QGroupBox { 
                font-weight: bold; font-size: 11pt; color: white;
                border: 2px solid #ffaa00; border-radius: 8px; margin-top: 10px; 
            }
            QGroupBox::title { subcontrol-origin: margin; left: 15px; padding: 0 5px; }
        """)
        
        layout_control = QVBoxLayout()
        layout_control.setSpacing(10)
        layout_control.setContentsMargins(15, 25, 15, 15)

        # --- Fila 1: Botones del Sistema SCADA ---
        layout_botones_prog = QHBoxLayout()
        self.btn_iniciar = QPushButton("▶ INICIAR")
        self.btn_pausa = QPushButton("⏸ PAUSA")
        self.btn_detener = QPushButton("⏹ FIN")

        # Estilo base para botones
        estilo_btn = """
            QPushButton {
                background-color: #333; color: white; font-weight: bold;
                border-radius: 4px; padding: 8px; border: 1px solid #666;
            }
            QPushButton:hover { background-color: #555; }
            QPushButton:pressed { background-color: #222; }
        """
        # Personalizamos colores
        self.btn_iniciar.setStyleSheet(estilo_btn.replace("#333", "#006600")) # Verde
        self.btn_pausa.setStyleSheet(estilo_btn.replace("#333", "#aa8800"))   # Amarillo
        self.btn_detener.setStyleSheet(estilo_btn.replace("#333", "#880000")) # Rojo

        layout_botones_prog.addWidget(self.btn_iniciar)
        layout_botones_prog.addWidget(self.btn_pausa)
        layout_botones_prog.addWidget(self.btn_detener)
        layout_control.addLayout(layout_botones_prog)

        # --- Separador Visual ---
        linea = QFrame()
        linea.setFrameShape(QFrame.HLine)
        linea.setFrameShadow(QFrame.Sunken)
        linea.setStyleSheet("background-color: #444;")
        layout_control.addWidget(linea)

        # --- Fila 2: Botones de Registro CSV ---
        layout_botones_csv = QHBoxLayout()
        self.btn_iniciar_csv = QPushButton("💾 INICIAR GUARDADO")
        self.btn_detener_csv = QPushButton("🛑 STOP Y GUARDAR")
        
        self.btn_iniciar_csv.setStyleSheet(estilo_btn.replace("#333", "#0055aa")) # Azul
        self.btn_detener_csv.setStyleSheet(estilo_btn.replace("#333", "#880000")) # Rojo

        layout_botones_csv.addWidget(self.btn_iniciar_csv)
        layout_botones_csv.addWidget(self.btn_detener_csv)
        layout_control.addLayout(layout_botones_csv)

        # Asignamos el layout al grupo y lo metemos al panel izquierdo
        grupo_control.setLayout(layout_control)
        layout_izq.addWidget(grupo_control)
        # ==========================================
        # ==========================================
        # CONEXIÓN DE SEÑALES (BOTONES)
        # ==========================================
        self.btn_iniciar.clicked.connect(self.cmd_iniciar)
        self.btn_pausa.clicked.connect(self.cmd_pausa)
        self.btn_detener.clicked.connect(self.cmd_detener)
        self.btn_iniciar_csv.clicked.connect(self.cmd_iniciar_csv)
        self.btn_detener_csv.clicked.connect(self.cmd_detener_csv)


        # 2. Consola de Diagnóstico
        self.consola = ConsolaDiagnostico()
        layout_izq.addWidget(self.consola)
        layout_principal.addWidget(panel_izquierdo)

        # ==========================================
        # PANEL DERECHO: Cuadrícula de Gráficas 3x3
        # ==========================================
        panel_derecho = QWidget()
        grid_graficas = QGridLayout(panel_derecho)
        grid_graficas.setContentsMargins(0, 0, 0, 0)
        layout_principal.addWidget(panel_derecho, stretch=1)

        self.modulos = {}
        
        # Gráfica 1: Las 4 Botellas juntas (Posición 0,0) - OCULTAMOS EL HEADER
        colores_b = ['#00ffff', '#ff00ff', '#ffff00', '#ffffff']
        self.mod_botellas = ModuloSensor("Tendencia Presiones", self.nombres_botellas, colores_b, "PSI", limites=(80.0, 90.0), mostrar_valores=False)
        grid_graficas.addWidget(self.mod_botellas, 0, 0)

        # Gráficas 2 a 9: Señales Analógicas
        posiciones = [(0,1), (0,2), (1,0), (1,1), (1,2), (2,0), (2,1), (2,2)]
        for i in range(8):
            nombre = config["esclavo"]["analogicos"][i]
            # BUSCAMOS LOS LÍMITES EN EL JSON
            lims = self.interlocks.get(nombre, self.interlocks.get("default", [2.5, 3.0]))

            mod = ModuloSensor(nombre, [nombre], ['#00ff00'], "V", limites=(lims[0], lims[1]))
            self.modulos[nombre] = mod
            fila, col = posiciones[i]
            grid_graficas.addWidget(mod, fila, col)

    # ==========================================
    # SLOTS DE CONTROL DE OPERACIÓN
    # ==========================================
    def cmd_iniciar(self):
        self.consola.log("[COMANDO] Reanudando comunicación con el Arduino...", "INFO")
        self.senal_cmd_iniciar.emit() # 🟢 Dispara la señal real

    def cmd_pausa(self):
        self.consola.log("[COMANDO] Lectura pausada. El puerto serie sigue abierto.", "ADVERTENCIA")
        self.senal_cmd_pausa.emit()   # 🟢 Dispara la señal real

    def cmd_detener(self):
        self.consola.log("[COMANDO] Deteniendo sistema SCADA. Cerrando puertos...", "ERROR")
        self.senal_cmd_detener.emit() # 🟢 Dispara la señal real

    def cmd_iniciar_csv(self):
        self.consola.log("[DATOS] Iniciando registro de variables en archivo CSV...", "INFO")
        self.senal_cmd_iniciar_csv.emit() # 🟢 Dispara la señal real

    def cmd_detener_csv(self):
        self.consola.log("[DATOS] Registro CSV detenido. Archivo guardado de forma segura.", "INFO")
        self.senal_cmd_detener_csv.emit() # 🟢 Dispara la señal real
    # ==========================================

    def actualizar(self, datos_esclavo):
        # Actualizar panel izquierdo leyendo límites dinámicos desde el JSON
        for i, val in enumerate(datos_esclavo["presiones"]):
            nombre_botella = self.nombres_botellas[i]
            limites_botella = self.interlocks.get(nombre_botella, [80.0, 90.0])
            lim_amarillo = limites_botella[0]
            lim_rojo = limites_botella[1]

            base_style = "background-color: black; font-size: 16pt; font-family: monospace; font-weight: bold; padding: 8px; border-radius: 4px;"
            if val < 0:
                self.labels_presion[i].setText("ERR")
                self.labels_presion[i].setStyleSheet(f"color: red; border: 1px solid red; {base_style}")
            elif val >= lim_rojo: # Umbral Crítico (Rojo) leido del JSON
                self.labels_presion[i].setText(f"{val:.2f}")
                self.labels_presion[i].setStyleSheet(f"color: red; border: 1px solid red; {base_style}")
            elif val >= lim_amarillo: # Umbral Advertencia (Amarillo) leido del JSON
                self.labels_presion[i].setText(f"{val:.2f}")
                self.labels_presion[i].setStyleSheet(f"color: yellow; border: 1px solid yellow; {base_style}")
            else: # Normal
                self.labels_presion[i].setText(f"{val:.2f}")
                self.labels_presion[i].setStyleSheet(f"color: cyan; border: 1px solid gray; {base_style}")
        
        # Actualizar gráfica de botellas
        self.mod_botellas.actualizar(datos_esclavo["presiones"])
        
        # Actualizar gráficas analógicas
        nombres = list(self.modulos.keys())
        for i, nombre in enumerate(nombres):
            self.modulos[nombre].actualizar([datos_esclavo["analogicos"][i]])

        # =====================================================================
        # 🟢 LÓGICA OPTIMIZADA DE ACTUALIZACIÓN DE BOTELLA ACTIVA
        # =====================================================================
        # Leemos el estado (por defecto -1 si no viene en el paquete)
        #print(f"-> DICCIONARIO ESCLAVO RECIBIDO: {datos_esclavo}")
        estado_botella = datos_esclavo.get("digital", -1)
        
        # SOLO ACTUALIZAR LA UI SI EL ESTADO HA CAMBIADO
        if estado_botella != self.ultimo_estado_botella:
            self.ultimo_estado_botella = estado_botella # Actualizamos la memoria
            
            # Estilo base para mantener la forma del recuadro
            estilo_base = "font-weight: bold; font-size: 13pt; font-family: Arial; border: 2px solid #ffaa00; border-radius: 6px; padding: 10px; background-color: black; margin-top: 5px; margin-bottom: 5px;"
            
            if estado_botella == 0:
                self.lbl_botella_activa.setText("ACTIVO: Botella 1")
                self.lbl_botella_activa.setStyleSheet(f"color: #00FF00; {estilo_base}")
            elif estado_botella == 1:
                self.lbl_botella_activa.setText("ACTIVO: Botella 2")
                self.lbl_botella_activa.setStyleSheet(f"color: #00FF00; {estilo_base}")
            elif estado_botella == 2:
                self.lbl_botella_activa.setText("ACTIVO: Botella 3")
                self.lbl_botella_activa.setStyleSheet(f"color: #00FF00; {estilo_base}")
            elif estado_botella == 3:
                self.lbl_botella_activa.setText("ACTIVO: Botella 4")
                self.lbl_botella_activa.setStyleSheet(f"color: #00FF00; {estilo_base}")
            else:
                self.lbl_botella_activa.setText("ACTIVO: NINGUNA")
                self.lbl_botella_activa.setStyleSheet(f"color: #00FFFF; {estilo_base}")

        


class VistaMaestro(QWidget):
    """VENTANA 2: Plato Intermedio (Maestro)"""
    def __init__(self, config):
        super().__init__()
        grid = QGridLayout(self)
        self.modulos = {}

        # 1. CARGAMOS EL JSON
        try:
            with open("config_interlocks.json", 'r') as f:
                self.interlocks = json.load(f)
        except Exception:
            self.interlocks = {}

        # 2. Temperatura y Humedad
        lim_t = self.interlocks.get("Temperatura", [35.0, 45.0])
        lim_h = self.interlocks.get("Humedad", [70.0, 85.0])

        mod_temp = ModuloSensor("Temperatura", ["Temp"], ['#ff5500'], "°C", limites=(lim_t[0], lim_t[1]))
        mod_hum = ModuloSensor("Humedad", ["Hum"], ['#00aaff'], "%", limites=(lim_h[0], lim_h[1]))
        self.modulos["temp"] = mod_temp
        self.modulos["hum"] = mod_hum
        grid.addWidget(mod_temp, 0, 0)
        grid.addWidget(mod_hum, 0, 1)

        # 3. Gráficas Analógicas (Maestro)
        posiciones = [(0,2), (1,0), (1,1), (1,2), (2,0), (2,1), (2,2), (3,0)]
        for i in range(8):
            nombre = config["maestro"]["analogicos"][i]
            lims = self.interlocks.get(nombre, self.interlocks.get("default", [2.5, 3.0]))

            mod = ModuloSensor(nombre, [nombre], ['#ffaa00'], "V", limites=(lims[0], lims[1]))
            self.modulos[nombre] = mod
            fila, col = posiciones[i]
            grid.addWidget(mod, fila, col)
        

        # =====================================================================
        # 🟢 GRAFICAS MULTILÍNEA PARA SENSOR INERCIAL BMI160
        # =====================================================================
        # Leemos los nombres directamente desde tu configuración JSON
        nombres_bmi = config["maestro"].get("i2c_BMI160", ["GyrX", "GyrY", "GyrZ", "AccX", "AccY", "AccZ"])
        nombres_gyro = nombres_bmi[0:3]  # ["GyrX", "GyrY", "GyrZ"]
        nombres_accel = nombres_bmi[3:6] # ["AccX", "AccY", "AccZ"]

        # Buscamos límites de alarma en interlocks, o usamos los rangos físicos por defecto
        lim_g = self.interlocks.get("Giroscopio", [-125.0, 125.0])
        lim_a = self.interlocks.get("Acelerometro", [-2.0, 2.0])

        # Paletas de colores dinámicas para identificar cada eje (X=Magenta, Y=Cyan, Z=Amarillo)
        colores_gyro = ['#ff00ff', '#00ffff', '#ffff00']
        colores_accel = ['#ff5555', '#55ff55', '#5555ff'] # (X=Rojo, Y=Verde, Z=Azul)

        # Instanciamos los módulos usando multilínea (mostrar_valores=False para no encimar textos)
        self.mod_gyro = ModuloSensor("Giroscopio BMI160", nombres_gyro, colores_gyro, "°/s", limites=(lim_g[0], lim_g[1]), mostrar_valores=False)
        self.mod_accel = ModuloSensor("Acelerómetro BMI160", nombres_accel, colores_accel, "g", limites=(lim_a[0], lim_a[1]), mostrar_valores=False)

        # Los ubicamos en los dos espacios vacíos de la última fila
        grid.addWidget(self.mod_gyro, 3, 1)
        grid.addWidget(self.mod_accel, 3, 2)

        

    def actualizar(self, datos_maestro):
        self.modulos["temp"].actualizar([datos_maestro["temperatura"]])
        self.modulos["hum"].actualizar([datos_maestro["humedad"]])
        
        nombres_ana = list(self.modulos.keys())[2:]
        for i, nombre in enumerate(nombres_ana):
            self.modulos[nombre].actualizar([datos_maestro["analogicos"][i]])

        # =====================================================================
        # 🟢 NUEVO: Actualizar curvas del BMI160 en tiempo real
        # =====================================================================
        datos_bmi = datos_maestro.get("bmi160", [0.0] * 6)
        # Enviamos las sublistas de 3 datos correspondientes a cada módulo gráfico
        self.mod_gyro.actualizar(datos_bmi[0:3])  # Pasa [GyrX, GyrY, GyrZ]
        self.mod_accel.actualizar(datos_bmi[3:6]) # Pasa [AccX, AccY, AccZ]



