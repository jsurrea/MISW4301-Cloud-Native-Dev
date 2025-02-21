class SagaLogger:
    def __init__(self):
        self.logs = []  # Lista para almacenar los logs
        self.compensation_commands = []  # Almacena comandos de compensación

    def log(self, message):
        self.logs.append(("INFO", message))

    def log_error(self, message):
        self.logs.append(("ERROR", message))

    def add_compensation(self, command):
        """Registra un comando de compensación."""
        self.compensation_commands.append(command)
        print(self.compensation_commands)

    def execute_compensations(self):
        """Ejecuta todas las compensaciones en orden inverso."""
        for cmd in self.compensation_commands[::-1]:
            try:
                cmd.execute()
                self.log(f"Compensación ejecutada: {cmd.__class__.__name__}")
            except Exception as e:
                self.log_error(f"Error en compensación: {e}")
