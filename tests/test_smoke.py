def test_python_environment_is_working():
    assert 1 + 1 == 2


def test_project_root_exists():
    from pathlib import Path

    project_root = Path(__file__).resolve().parents[1]
    assert (project_root / "webapp" / "package.json").is_file()
