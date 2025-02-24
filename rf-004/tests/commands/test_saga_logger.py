import pytest
from unittest.mock import Mock
from src.commands.saga_logger import SagaLogger

def test_saga_logger_log():
    logger = SagaLogger()
    logger.log("Test log message")
    assert logger.logs == [("INFO", "Test log message")]

def test_saga_logger_log_error():
    logger = SagaLogger()
    logger.log_error("Test error message")
    assert logger.logs == [("ERROR", "Test error message")]

def test_saga_logger_add_compensation():
    logger = SagaLogger()
    mock_command = Mock()
    logger.add_compensation(mock_command)
    assert logger.compensation_commands == [mock_command]

def test_saga_logger_execute_compensations():
    logger = SagaLogger()
    mock_command1 = Mock()
    mock_command2 = Mock()
    logger.add_compensation(mock_command1)
    logger.add_compensation(mock_command2)

    logger.execute_compensations()

    mock_command2.execute.assert_called_once()
    mock_command1.execute.assert_called_once()
    assert len(logger.logs) == 2
    assert logger.logs[0][1] == "Compensación ejecutada: Mock"
    assert logger.logs[1][1] == "Compensación ejecutada: Mock"

def test_saga_logger_execute_compensations_error():
    logger = SagaLogger()
    mock_command = Mock()
    mock_command.execute.side_effect = Exception("Test error")
    logger.add_compensation(mock_command)

    logger.execute_compensations()

    mock_command.execute.assert_called_once()
    assert len(logger.logs) == 1
    assert logger.logs[0][1] == "Error en compensación: Test error"