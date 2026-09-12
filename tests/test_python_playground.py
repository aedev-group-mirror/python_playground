""" unit tests """
from ae.base import round_traditional

from python_playground import __version__ as pkg_version


def test_version():
    assert pkg_version


class TestLanguage:
    def test_rounding(self):
        assert round(1.5) == 2
        assert round_traditional(1.5) == 2

        assert round(0.075, 2) == 0.07
        assert round_traditional(0.075, 2) == 0.08

    def test_startswith_with_empty_tuple_results_in_false(self):
        assert "any string".startswith("") is True
        assert "any string".startswith(("", )) is True
        # needed by aedev_project_manager.utils.package_code_files()/.import_dependencies()
        assert "any string".startswith(()) is False
