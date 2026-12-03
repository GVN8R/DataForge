
from dataforge.logging_config import configure_logging


def test_configure_logging_creates_directory(tmp_path):
    log_file = tmp_path / "logs" / "dataforge.log"

    configure_logging(log_file)

    assert log_file.parent.exists()


def test_configure_logging_writes_messages(tmp_path):
    log_file = tmp_path / "dataforge.log"

    logger = configure_logging(log_file)
    logger.info("Test message")

    for handler in logger.handlers:
        handler.flush()

    assert "Test message" in log_file.read_text(
        encoding="utf-8"
    )


def test_configure_logging_returns_dataforge_logger(tmp_path):
    logger = configure_logging(tmp_path / "dataforge.log")

    assert logger.name == "dataforge"
