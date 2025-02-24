import pytest
from abc import ABC
from src.commands.base_command import BaseCommand

def test_base_command_execute_not_implemented():
    """
    Se espera que llamar a execute en BaseCommand directamente lance un NotImplementedError.
    """
    class IncompleteCommand(BaseCommand):
        def execute(self):
            super().execute()  # Llama al método abstracto de BaseCommand

    command = IncompleteCommand()  # Ahora sí se puede instanciar
    with pytest.raises(NotImplementedError) as exc_info:
        command.execute()
    
    assert "Please implement in subclass" in str(exc_info.value)
