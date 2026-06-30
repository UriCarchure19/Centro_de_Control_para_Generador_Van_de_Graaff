class AcondicionadorSenales:
    def __init__(self):
        # Parámetros según la hoja de datos NPI-19
        self.CUENTAS_MIN = 1638.0
        self.CUENTAS_MAX = 14746.0
        self.DIVISOR = self.CUENTAS_MAX - self.CUENTAS_MIN # 13108.0

    def cuentas_a_presion(self, cuentas_crudas, p_max=100.0, p_min=0.0):
        """
        Convierte los 14 bits del NPI-19 a la unidad de presión real.
        Maneja los códigos de error -1.0 (fallo sensor) y -2.0 (desconectado).
        """
        if cuentas_crudas < 0:
            return cuentas_crudas # Retornamos el código de error tal cual

        # Aplicamos la fórmula: P = ((Cuentas - C_min) / (C_max - C_min)) * (Pmax - Pmin) + Pmin
        presion = ((cuentas_crudas - self.CUENTAS_MIN) / self.DIVISOR) * (p_max - p_min) + p_min
        return round(presion, 2)

    def mv_a_voltaje_real(self, milivoltios, factor_escala=1.0):
        """
        Para tus 8 canales analógicos. 
        Si tienes un divisor de tensión, aquí aplicas el factor de escala.
        """
        voltaje = (milivoltios / 1000.0) * factor_escala
        return round(voltaje, 3)