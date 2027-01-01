import csv
from datetime import datetime
from pathlib import Path
import re

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

DAILY_REPORT_DIR = Path("daily report")
TEST_CASES_CSV = Path("test_cases.csv")

HEADER_FILL = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
HEADER_FONT = Font(color="FFFFFF", bold=True, size=11)
STATUS_STYLES = {
    "PASS": (PatternFill(start_color="DCFCE7", end_color="DCFCE7", fill_type="solid"), Font(color="166534", bold=True)),
    "FAIL": (PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid"), Font(color="991B1B", bold=True)),
    "SKIP": (PatternFill(start_color="FEF9C3", end_color="FEF9C3", fill_type="solid"), Font(color="854D0E", bold=True)),
}


def load_test_case_catalog() -> dict[str, dict[str, str]]:
    """Map Test_ID (e.g. TC_HOME_001) to metadata from test_cases.csv."""
    catalog: dict[str, dict[str, str]] = {}
    if not TEST_CASES_CSV.exists():
        return catalog
    with TEST_CASES_CSV.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            tc_id = row.get("Test_ID", "").strip()
            if tc_id:
                catalog[tc_id] = row
    return catalog


def extract_test_case_id(nodeid: str) -> str:
    """Extract TC_XXX_NNN from a pytest nodeid such as tests/test_home_and_nav.py::test_tc_home_001_..."""
    match = re.search(r"test_(tc_[a-z]+_\d+)", nodeid, re.IGNORECASE)
    return match.group(1).upper() if match else nodeid.split("::")[-1]


def _style_header(ws):
    for cell in ws[1]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[1].height = 24
    ws.freeze_panes = "A2"


def _autofit_columns(ws, max_width: int = 55):
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        longest = max((len(str(c.value or "")) for c in col), default=10)
        ws.column_dimensions[col_letter].width = min(max(longest + 4, 12), max_width)


def _clean_bug_message(longrepr_text: str) -> str:
    if not longrepr_text:
        return ""
    lines = [ln.strip() for ln in longrepr_text.splitlines() if ln.strip()]
    for ln in lines:
        if ln.startswith("E   "):
            return ln[4:].strip()[:300]
    return lines[-1][:300] if lines else ""


def write_daily_excel_report(
    records: list[dict],
    *,
    base_url: str,
    browser_name: str,
    headless: bool,
    run_started_at: datetime,
    run_duration_sec: float,
) -> Path:
    """Create or update today's Excel report inside `daily report/`."""
    DAILY_REPORT_DIR.mkdir(parents=True, exist_ok=True)
    report_path = DAILY_REPORT_DIR / f"daily_report_{run_started_at.strftime('%Y-%m-%d')}.xlsx"

    catalog = load_test_case_catalog()
    wb = load_workbook(report_path) if report_path.exists() else Workbook()

    # 1. Summary sheet (appends one row per run on that date)
    if "Summary" in wb.sheetnames:
        ws_sum = wb["Summary"]
    else:
        ws_sum = wb.active
        ws_sum.title = "Summary"
        ws_sum.append([
            "Run #",
            "Run Timestamp",
            "Base URL",
            "Browser",
            "Mode",
            "Total",
            "Passed",
            "Failed",
            "Skipped",
            "Bugs Found",
            "Pass %",
            "Duration (s)",
        ])
        _style_header(ws_sum)

    total = len(records)
    passed = sum(1 for r in records if r["status"] == "PASS")
    failed = sum(1 for r in records if r["status"] == "FAIL")
    skipped = sum(1 for r in records if r["status"] == "SKIP")
    pass_pct = round((passed / total) * 100, 1) if total else 0.0
    run_num = ws_sum.max_row  # header is row 1, so next run # equals current max_row

    ws_sum.append([
        run_num,
        run_started_at.strftime("%Y-%m-%d %H:%M:%S"),
        base_url,
        browser_name,
        "Headless" if headless else "Headed (UI)",
        total,
        passed,
        failed,
        skipped,
        failed,
        f"{pass_pct}%",
        round(run_duration_sec, 2),
    ])
    _autofit_columns(ws_sum)

    # 2. Test Cases sheet (rebuilt with latest run details)
    if "Test Cases" in wb.sheetnames:
        del wb["Test Cases"]
    ws_tc = wb.create_sheet("Test Cases")
    ws_tc.append([
        "Test Case ID",
        "Module",
        "Title",
        "Pytest Name",
        "Status",
        "Bug / Failure Details",
        "Duration (s)",
        "Screenshot",
        "Run Timestamp",
    ])
    _style_header(ws_tc)

    # 3. Bugs sheet (rebuilt with failed items from latest run)
    if "Bugs" in wb.sheetnames:
        del wb["Bugs"]
    ws_bugs = wb.create_sheet("Bugs")
    ws_bugs.append([
        "Bug ID",
        "Test Case ID",
        "Module",
        "Test Title",
        "Failure / Bug Details",
        "Screenshot",
        "Reported At",
    ])
    _style_header(ws_bugs)

    bug_count = 0
    for rec in records:
        tc_id = extract_test_case_id(rec["nodeid"])
        meta = catalog.get(tc_id, {})
        module = meta.get("Module", rec.get("module", ""))
        title = meta.get("Title", rec["name"])
        status = rec["status"]
        bug_detail = _clean_bug_message(rec.get("error", ""))
        screenshot = rec.get("screenshot", "")
        ts_str = run_started_at.strftime("%Y-%m-%d %H:%M:%S")

        ws_tc.append([
            tc_id,
            module,
            title,
            rec["name"],
            status,
            bug_detail if status == "FAIL" else ("Skipped: " + bug_detail if status == "SKIP" and bug_detail else ""),
            round(rec.get("duration", 0.0), 2),
            screenshot,
            ts_str,
        ])
        status_cell = ws_tc.cell(row=ws_tc.max_row, column=5)
        if status in STATUS_STYLES:
            fill, font = STATUS_STYLES[status]
            status_cell.fill = fill
            status_cell.font = font
            status_cell.alignment = Alignment(horizontal="center")

        if status == "FAIL":
            bug_count += 1
            ws_bugs.append([
                f"BUG-{tc_id}",
                tc_id,
                module,
                title,
                bug_detail or "Test assertion/execution failed",
                screenshot,
                ts_str,
            ])

    if bug_count == 0:
        ws_bugs.append(["-", "-", "-", "No bugs found in this run", "", "", run_started_at.strftime("%Y-%m-%d %H:%M:%S")])

    _autofit_columns(ws_tc)
    _autofit_columns(ws_bugs)
    wb.save(report_path)
    return report_path
