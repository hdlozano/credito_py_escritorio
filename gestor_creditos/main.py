# gestor_creditos/main.py

# Primero inicializamos el logging
from gestor_creditos.model.logger_config import init_logging
init_logging()

# Luego importamos el resto de módulos
from gestor_creditos.view.form_loguin import App

# Crear y ejecutar la aplicación
if __name__ == "__main__":
    App()


