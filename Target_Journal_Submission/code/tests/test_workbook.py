"""The spreadsheet tool must give the same numbers as compare_models.py on the example files."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT), str(ROOT / "experiments")]
import numpy as np, pandas as pd, pytest
from compare_models import compare, compare_classes
openpyxl = pytest.importorskip("openpyxl"); F = ROOT.parent / "supplementary/Model_comparison_tool.xlsx"
def values(sheet): w = openpyxl.load_workbook(F, data_only=True)[sheet]; return {w[f"I{r}"].value: w[f"J{r}"].value for r in range(2, 14)}, w
def test_classes():
    v, _ = values("Classes"); e = pd.read_csv(ROOT / "example/example_classes.csv"); r = compare_classes(e.label, e.plsda, e.svm, e.patient)
    assert v["Independent groups"] == r["groups"]; np.testing.assert_allclose([v["Mean difference A - B (positive: B is better)"], v["95% interval, lower"], v["95% interval, upper"], v["p-value, t-test over groups"]], [r["difference"], r["low"], r["high"], r["p_groups"]], rtol=1e-6)
def test_concentrations():
    v, _ = values("Concentrations"); e = pd.read_csv(ROOT / "example/example.csv"); r = compare(e.reference, e.pls, e.cnn, e.project)
    np.testing.assert_allclose([v["Typical error ratio, RMSEP A / B"], v["p-value, t-test on group MSE (main test)"], v["p-value, t-test on log ratios"], v["p-value, two-scale rule (stricter option)"]], [r["rmse_ratio"], r["p_group_means"], r["p_log_ratio"], r["p_two_scale"]], rtol=1e-6)
def test_planning():
    from extension_analysis import needed
    w = openpyxl.load_workbook(F, data_only=True)["Planning"]; assert abs(w["B4"].value - needed(w["B2"].value, w["B3"].value)) <= 1; assert abs(w["B10"].value - needed(-np.log(1 - w["B8"].value), w["B9"].value)) <= 1
