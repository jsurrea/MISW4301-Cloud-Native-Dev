from .base_command import BaseCommand
from ..session import Session
from ..models import Route

class ResetRoutes(BaseCommand):
    def __init__(self):
        pass

    def execute(self):
        session = Session()
        try:
            session.query(Route).delete()  # Eliminar todas las rutas
            session.commit()
        except Exception as e:
            session.rollback()  # Deshacer cambios en caso de error
            raise e  # Lanzar nuevamente la excepción
        finally:
            session.close()  # Cerrar la sesión

        return {"msg": "Todos los datos fueron eliminados"}
