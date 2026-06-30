import json
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
import pyqtgraph as pg
import numpy as np

class PanelGraficas(QWidget):
    def __init__(self, puntos_historial=200, ruta_config="config_sensores.json"):
        super().__init__()
        self.layout_principal = QVBoxLayout(self)
        self.puntos_historial = puntos_historial

        # Cargar nombres para las leyendas de las gráficas
        try:
            with open(ruta_config, 'r') as f:
                self.config = json.load(f)
        except:
            self.config = None

        titulo = QLabel("TENDENCIAS EN TIEMPO REAL")
        titulo.setFont(QFont("Arial", 12, QFont.Bold))
        titulo.setAlignment(Qt.AlignCenter)
        self.layout_principal.addWidget(titulo)

        pg.setConfigOption('background', '#1e1e1e')
        pg.setConfigOption('foreground', 'w')
        pg.setConfigOption('antialias', True)

        # --- 1. Gráfica NODO A: Presiones de Botellas ---
        self.plot_presion = pg.PlotWidget(title="Nodo A: Presión de Botellas (PSI)")
        self.plot_presion.showGrid(x=True, y=True, alpha=0.3)
        self.plot_presion.addLegend() # Añadimos cuadro de leyendas
        self.layout_principal.addWidget(self.plot_presion)

        self.lineas_presion = []
        colores_p = ['#00ffff', '#ff00ff', '#ffff00', '#ffffff']
        for i in range(4):
            nombre = self.config["esclavo"]["i2c"][i] if self.config else f"P{i}"
            curva = self.plot_presion.plot(pen=pg.mkPen(colores_p[i], width=2), name=nombre)
            self.lineas_presion.append(curva)

        # --- 2. Gráfica NODO B: Voltajes Críticos (Maestro) ---
        self.plot_analog = pg.PlotWidget(title="Nodo B: Variables Críticas (V)")
        self.plot_analog.showGrid(x=True, y=True, alpha=0.3)
        self.plot_analog.addLegend()
        self.layout_principal.addWidget(self.plot_analog)

        self.lineas_analog = []
        colores_a = ['#00ff00', '#ffaa00', '#0088ff'] # Solo graficaremos 3: X-field, Focus, Extractor
        for i in range(3):
            nombre = self.config["maestro"]["analogicos"][i] if self.config else f"A{i}"
            curva = self.plot_analog.plot(pen=pg.mkPen(colores_a[i], width=2), name=nombre)
            self.lineas_analog.append(curva)

        # Buffers de datos
        self.datos_p = np.zeros((4, self.puntos_historial))
        self.datos_a = np.zeros((3, self.puntos_historial))

    def actualizar_datos(self, datos_dict):
        """Actualiza dibujando las Presiones del Esclavo y los Análogos del Maestro"""
        self.datos_p = np.roll(self.datos_p, -1, axis=1)
        self.datos_a = np.roll(self.datos_a, -1, axis=1)

        # Extraer presiones del Esclavo
        for i in range(4):
            val_p = datos_dict["esclavo"]["presiones"][i]
            self.datos_p[i, -1] = val_p if val_p >= 0 else 0

        # Extraer X-field, Focus, Extractor del Maestro
        for i in range(3):
            val_a = datos_dict["maestro"]["analogicos"][i]
            self.datos_a[i, -1] = val_a

        # Actualizar las líneas
        for i in range(4):
            self.lineas_presion[i].setData(self.datos_p[i])
        for i in range(3):
            self.lineas_analog[i].setData(self.datos_a[i])