from PyQt5.QtWidgets import QTextEdit
from datetime import datetime

class ConsolaDiagnostico(QTextEdit):
    def __init__(self):
        super().__init__()
        self.setReadOnly(True) # El usuario no puede escribir en ella
        self.setStyleSheet("background-color: #1e1e1e; color: #d4d4d4; font-family: 'Courier New';")
        self.append("--- Consola de Diagnóstico Iniciada ---")

    def log(self, mensaje, tipo="INFO"):
        hora = datetime.now().strftime("%H:%M:%S")
        color = "white"
        if tipo == "ERROR": color = "#ff5555"
        elif tipo == "ADVERTENCIA": color = "#f1fa8c"
        
        html = f'<span style="color: gray;">[{hora}]</span> <span style="color: {color};">[{tipo}] {mensaje}</span>'
        self.append(html)
        # Auto-scroll al final
        self.verticalScrollBar().setValue(self.verticalScrollBar().maximum())