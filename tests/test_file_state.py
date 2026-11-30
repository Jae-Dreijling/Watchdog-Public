from core.state import FileState


def test_file_state_initial_values():
    # Arrange & Act
    state = FileState()

    # Assert
    assert state.position == 0
    assert state.last_activity is not None
