import unittest
from unittest.mock import MagicMock
from src.commands.base_command import BaseCommand


class TestBaseCommand(unittest.TestCase):
    def test_cannot_instantiate_base_command(self):
        with self.assertRaises(TypeError):
            BaseCommand()

    def test_subclass_must_define_execute_method(self):
        class IncompleteCommand(BaseCommand):
            pass

        with self.assertRaises(TypeError):
            IncompleteCommand()

    def test_subclass_must_implement_execute_method(self):
        class RaisesCommand(BaseCommand):
            def execute(self):
                super().execute()

        with self.assertRaises(NotImplementedError):
            RaisesCommand().execute()

    def test_subclass_execute_method_called(self):
        class SampleCommand(BaseCommand):
            def execute(self):
                return "Executed"

        command = SampleCommand()
        result = command.execute()

        self.assertEqual(result, "Executed")

    def test_mocked_execute_method(self):
        class MockCommand(BaseCommand):
            def execute(self):
                pass

        command = MockCommand()
        command.execute = MagicMock(return_value="Mocked Execution")

        result = command.execute()
        command.execute.assert_called_once()
        self.assertEqual(result, "Mocked Execution")
