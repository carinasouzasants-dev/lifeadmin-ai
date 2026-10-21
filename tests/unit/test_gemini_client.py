from src.ai.gemini_client import is_temporary_error


def test_overload_errors_are_retried():
    assert is_temporary_error(RuntimeError("503 UNAVAILABLE"))
    assert is_temporary_error(RuntimeError("429 RESOURCE_EXHAUSTED"))


def test_configuration_errors_are_not_retried():
    error = RuntimeError("GEMINI_API_KEY was not found in .env.")

    assert not is_temporary_error(error)
