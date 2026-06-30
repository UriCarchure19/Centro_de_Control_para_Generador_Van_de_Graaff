import numpy as np
import pyqtgraph as pg
from PyQt5.QtWidgets import QVBoxLayout, QHBoxLayout, QLabel, QFrame
from PyQt5.QtCore import Qt

class ModuloSensor(QFrame):
    def __init__(self, titulo, lineas_nombres, colores, unidad="V", limites=(2.0, 2.5), puntos=200, mostrar_valores=True):
        super().__init__()
        self.setStyleSheet("ModuloSensor { border: 1px solid #555555; border-radius: 5px; background-color: #1e1e1e; }")
        self.layout_principal = QVBoxLayout(self)
        self.layout_principal.setContentsMargins(5, 5, 5, 5)

        self.mostrar_valores = mostrar_valores

        # --- HEADER (Título, Valor y LED) ---
        header_layout = QHBoxLayout()
        
        lbl_titulo = QLabel(f"{titulo}:")
        lbl_titulo.setStyleSheet("color: white; font-weight: bold; font-size: 11pt;")
        header_layout.addWidget(lbl_titulo)
        
        self.lbl_valor = QLabel(f"0.000 {unidad}")
        self.lbl_valor.setStyleSheet("""
            background-color: black; color: #00ff00; 
            font-family: monospace; font-size: 14pt; font-weight: bold;
            border: 1px solid gray; padding: 2px;
        """)
        self.lbl_valor.setAlignment(Qt.AlignCenter)
        self.lbl_valor.setMinimumWidth(100)
        header_layout.addWidget(self.lbl_valor)
        
        self.led = QLabel()
        self.led.setFixedSize(24, 24)
        self.set_led_color("green")
        header_layout.addWidget(self.led)
        
        # Ocultar el display digital y el LED si así se solicita
        if not self.mostrar_valores:
            self.lbl_valor.hide()
            self.led.hide()
        
        self.layout_principal.addLayout(header_layout)

        # --- GRÁFICA ---
        self.plot = pg.PlotWidget()
        self.plot.showGrid(x=True, y=True, alpha=0.3)
        self.plot.setMouseEnabled(x=False, y=False)
        
        # Si ocultamos los valores y hay varias líneas, forzamos a mostrar la leyenda
        if not self.mostrar_valores and len(lineas_nombres) > 1:
            self.plot.addLegend(offset=(10, 10))

        self.layout_principal.addWidget(self.plot)

        self.num_lineas = len(lineas_nombres)
        self.curvas = []
        self.datos = np.zeros((self.num_lineas, puntos))
        
        for i in range(self.num_lineas):
            c = self.plot.plot(pen=pg.mkPen(colores[i], width=2), name=lineas_nombres[i])
            self.curvas.append(c)

        self.limite_amarillo = limites[0]
        self.limite_rojo = limites[1]
        self.unidad = unidad

    def set_led_color(self, color):
        colores_hex = {"green": "#00aa00", "yellow": "#ffaa00", "red": "#ff0000"}
        c = colores_hex.get(color, "gray")
        self.led.setStyleSheet(f"background-color: {c}; border-radius: 12px; border: 1px solid black;")

    def actualizar(self, valores):
        self.datos = np.roll(self.datos, -1, axis=1)
        
        max_val = -9999
        for i in range(self.num_lineas):
            val = valores[i]
            self.datos[i, -1] = val
            self.curvas[i].setData(self.datos[i])
            if val > max_val: max_val = val

        if self.mostrar_valores:
            self.lbl_valor.setText(f"{valores[0]:.3f} {self.unidad}")
            if max_val >= self.limite_rojo:
                self.set_led_color("red")
                self.lbl_valor.setStyleSheet("background-color: black; color: #ff0000; font-family: monospace; font-size: 14pt; font-weight: bold;")
            elif max_val >= self.limite_amarillo:
                self.set_led_color("yellow")
                self.lbl_valor.setStyleSheet("background-color: black; color: #ffaa00; font-family: monospace; font-size: 14pt; font-weight: bold;")
            else:
                self.set_led_color("green")
                self.lbl_valor.setStyleSheet("background-color: black; color: #00ff00; font-family: monospace; font-size: 14pt; font-weight: bold;")