import sys
from PyQt5.QtWidgets import QApplication, QDialog
from interfaz.ventana_arranque import VentanaArranque
from interfaz.ventana_principal import VentanaPrincipal
from comunicaciones.lector_serial import LectorSerial
from logica.procesador_datos import ProcesadorDatos
from almacenamiento.registrador_archivos import RegistradorArchivos

# =========================================================================
# 🟢 CLASE RECEPTORA GLOBAL DE PRINTS
# =========================================================================
class RedirectorConsola:
    """Intercepta los print() normales de Python y los manda a la consola SCADA."""
    def __init__(self, funcion_log):
        self.funcion_log = funcion_log
        self.buffer = ""

    def write(self, texto):
        # Los print() a veces envían trozos de texto. Juntamos y separamos por saltos de línea.
        self.buffer += texto
        if "\n" in self.buffer:
            lineas = self.buffer.split("\n")
            # Enviamos cada línea completa a la consola visual
            for linea in lineas[:-1]:
                if linea.strip():  # Evitamos líneas vacías molestas
                    self.funcion_log(linea, "INFO")
            self.buffer = lineas[-1]

    def flush(self):
        """Requerido por el sistema de salida de Python."""
        pass


def main():
    app = QApplication(sys.argv)

    # 1. Lanzar Ventana de Arranque para seleccionar puerto
    ventana_inicio = VentanaArranque()
    
    if ventana_inicio.exec_() != QDialog.Accepted:
        print("Inicialización cancelada por el usuario.")
        sys.exit(0)
        
    # 2. Recuperar el puerto dinámico seleccionado
    puerto_seleccionado = ventana_inicio.puerto_seleccionado
    print(f"Puerto configurado para el sistema: {puerto_seleccionado}")

    # 3. Inicializar Componentes de Lógica
    procesador = ProcesadorDatos()
    registrador = RegistradorArchivos()
    lector = LectorSerial(puerto=puerto_seleccionado, baudrate=115200) # 🟢 PUERTO DINÁMICO PASADO AQUÍ

    # 4. Inicializar Interfaz Gráfica Principal
    # (Asumiendo que dentro de tu contenedor principal viven la VistaEsclavo y VistaMaestro)
    interfaz_scada = VentanaPrincipal(procesador.config)  # 🟢 Llama a tu clase real
    procesador.log_creado.connect(interfaz_scada.vista_esclavo.consola.log) # 🟢
    vista_esclavo = interfaz_scada.vista_esclavo  # Acceso directo a la ventana del esclavo

    # ===================================================
    # 🟢 CONEXIONES CRUCIALES DE EVENTOS (EL PEGAMENTO)
    # ===================================================
    
    # Flujo de datos entrantes: Lector -> Procesador -> Gráficas y CSV
    lector.datos_recibidos.connect(procesador.procesar_cadena)
    
    # Cuando el procesador tenga el JSON listo, actualiza UI y evalúa si escribe en CSV
    procesador.datos_listos.connect(interfaz_scada.actualizar_datos)
    procesador.datos_listos.connect(registrador.guardar_fila) 

    # Conexión de los Botones Físicos de Operación hacia sus acciones reales en la lógica
    vista_esclavo.senal_cmd_iniciar.connect(lector.reanudar)
    vista_esclavo.senal_cmd_pausa.connect(lector.pausar)
    vista_esclavo.senal_cmd_detener.connect(lector.detener)

    # =====================================================================
    # 🟢 LA LÍNEA MÁGICA QUE FALTABA PARA ACTIVAR LA REDIRECCIÓN
    # =====================================================================
    sys.stdout = RedirectorConsola(vista_esclavo.consola.log)

    
    # Conexión de los Botones CSV hacia las funciones del Registrador
    vista_esclavo.senal_cmd_iniciar_csv.connect(registrador.iniciar_nuevo_registro)
    vista_esclavo.senal_cmd_detener_csv.connect(registrador.detener_registro)

    # 5. Arrancar Hilo de Lectura y Mostrar Interfaz
    #lector.start()
    #interfaz_scada.showMaximized()

    lector.pausar()  # 🟢 OBLIGAMOS AL LECTOR A INICIAR PAUSADO
    lector.start()   # ENCENDEMOS EL HILO (pero como está pausado, no enviará datos aún)
    
    interfaz_scada.showMaximized()

    sys.exit(app.exec_())

if __name__ == "__main__":
    main()