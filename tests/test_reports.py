from app.services.report_service import generate_report


def test_report_module_imports():
    assert callable(generate_report)
