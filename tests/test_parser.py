from core.parser import contains_error


def test_contains_error_detects_keyword():
    # Arrange
    line = "CRITICAL failure occurred"

    # Act
    result = contains_error(line, ["ERROR", "CRITICAL"])

    # Assert
    assert result is True


def test_contains_error_no_match():
    # Arrange
    line = "INFO everything is fine"

    # Act
    result = contains_error(line, ["ERROR"])

    # Assert
    assert result is False
