# SCADA - Centro de Control para Generador Van de Graaff ⚡

Este es un sistema de supervisión, control y adquisición de datos (SCADA) modular desarrollado en Python utilizando **PyQt5** y **PyQtGraph**. El software está diseñado específicamente para monitorear y control en los voltajes de operacion en el acelerador Van de Graaff 5.5.

La arquitectura sigue un modelo descentralizado de comunicación serial con nodos distribuidos (Plato Superior/Esclavo y Plato Intermedio/Maestro).

## 🚀 Características Principales

- **Monitoreo en Tiempo Real:** Gráficas concurrentes de alta velocidad para variables analógicas, tendencias térmicas, humedad, presion en las botellas de los gases para acelerar y corriente de ionizacion.
- **Integración de Sensor Inercial (IMU):** Procesamiento de datos en crudo del sensor **BMI160** (vía I2C en el Nodo Maestro) para el análisis de vibraciones mecánicas (Acelerómetro $\pm2g$) y estabilidad estructural (Giroscopio $\pm125^\circ/s$).
- **Sistema de Interlocks Basado en JSON:** Lógica de alarmas dinámicas configurable por software que evalúa umbrales críticos de operación.
- **Data Logger Automatizado:** Registro síncrono de telemetría en formato CSV con marcas de tiempo de alta precisión (milisegundos) para análisis posterior.
- **Control Remoto de Operación:** Interfaz con estados de control (Iniciar, Pausar, Detener) y comandos hacia el hardware.

## 📁 Estructura del Proyecto

El software se diseñó bajo un esquema modular y limpio para facilitar su escalabilidad:

- `📦 interfaz/`: Contiene las vistas del SCADA, paneles gráficos, sinópticos y la consola de diagnóstico en tiempo real.
- `📦 logica/`: Motores de procesamiento de datos, acondicionamiento de señales físicas y monitores de alarmas de interlocks.
- `📦 comunicaciones/`: Hilos de ejecución en segundo plano (`QThread`) encargados de la lectura no bloqueante del puerto serie.
- `📦 almacenamiento/`: Módulo encargado de la persistencia y manipulación de archivos en disco duro (CSV).
- `📄 main.py`: Punto de entrada principal que orquesta los hilos de comunicación y las interfaces gráficas.

## 🛠️ Instalación y Requisitos

1. Clona este repositorio:
   ```bash
   git clone [https://github.com/TU_USUARIO/CentroControl_VanDeGraaff.git](https://github.com/TU_USUARIO/CentroControl_VanDeGraaff.git)
   cd CentroControl_VanDeGraaff
