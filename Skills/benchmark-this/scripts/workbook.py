"""Create the Excel workbook and its live scoring formulas."""

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from benchmark_data import INDEX, METRICS, OBS_FIELDS, WEIGHTS, key


def append_text(sheet, values):
    sheet.append(values)
    for cell in sheet[sheet.max_row]:
        if isinstance(cell.value, str):
            cell.data_type = "s"


def append_observations(sheet, observations):
    append_text(sheet, OBS_FIELDS)
    for row in observations.values():
        append_text(sheet, [row.get(field) for field in OBS_FIELDS])
    return {pair: n for n, pair in enumerate(observations, 2)}


def new_workbook(models, obs, raw, indexes, seats, quota, prior, changes, provenance, event, previous_label, platform="Buzz"):
    workbook = Workbook()
    raw_sheet = workbook.active
    raw_sheet.title = "Raw Scores"
    source_rows = append_observations(raw_sheet, obs)
    norm = workbook.create_sheet("Normalized")
    weights = workbook.create_sheet("Role Weights")
    role = workbook.create_sheet("Role Scores")
    pareto = workbook.create_sheet("Cost Speed Pareto")
    mapping = workbook.create_sheet(f"{platform} Seat Mapping")

    append_text(norm, ("Model x Effort", *raw))
    append_text(weights, ("Profile", *raw, "Total"))
    end = get_column_letter(len(raw) + 1)
    total = get_column_letter(len(raw) + 2)
    for n, (profile, distribution) in enumerate(WEIGHTS.items(), 2):
        append_text(weights, (profile, *(distribution.get(metric, 0) for metric in raw)))
        weights[f"{total}{n}"] = f"=SUM(B{n}:{end}{n})"
        for col in range(2, len(raw) + 3):
            weights.cell(n, col).number_format = "0%"

    append_text(role, ("Model x Effort", *WEIGHTS))
    append_text(pareto, ("Model x Effort", "Index Score", "USD/Task", "Minutes/Task", "Pareto Status"))
    by_pair = {pair: n for n, pair in enumerate(models, 2)}
    last = len(models) + 1
    ranges = ["$%s$2:$%s$%s" % (c, c, last) for c in "BCD"]
    for pair, n in by_pair.items():
        for sheet in (norm, role, pareto):
            append_text(sheet, (models[pair]["label"],))
        for col, (metric, available) in enumerate(raw.items(), 2):
            if pair not in available:
                continue
            value = f"'Raw Scores'!F{source_rows[(*pair, metric)]}"
            group = ",".join(f"'Raw Scores'!F{source_rows[(*p, metric)]}" for p in available)
            low, high = f"MIN({group})", f"MAX({group})"
            norm.cell(n, col, f'=IF(NOT(ISNUMBER({value})),"",IF({high}={low},50,100*({value}-{low})/({high}-{low})))')
            norm.cell(n, col).number_format = "0.0"
        for col in range(2, len(WEIGHTS) + 2):
            data = f"Normalized!B{n}:{end}{n}"
            wgt = f"'Role Weights'!B{col}:{end}{col}"
            weight_sum = f"'Role Weights'!{total}{col}"
            formula = (
                f'=IF(OR(ABS({weight_sum}-1)>0.000001,MIN({wgt})<0,COUNT({wgt})<COLUMNS({wgt}),'
                f'SUMPRODUCT(--(ISNUMBER({data})=FALSE),{wgt})>0),"",SUMPRODUCT({data},{wgt}))'
            )
            role.cell(n, col, formula).number_format = "0.0"

        if pair in indexes:
            source = source_rows[(*pair, INDEX)]
            for col, letter in enumerate("FGI", 2):
                ref = f"'Raw Scores'!{letter}{source}"
                pareto.cell(n, col, f'=IF(ISNUMBER({ref}),{ref},"")')
            pareto.cell(n, 3).number_format = "$0.00"
            pareto.cell(n, 4).number_format = "0.0"
        counts = []
        for operators in ((">", "<=", "<="), (">=", "<", "<="), (">=", "<=", "<")):
            conditions = [f'{r},"{op}"&{c}{n},{r},"<>"' for r, op, c in zip(ranges, operators, "BCD")]
            counts.append("COUNTIFS(" + ",".join(conditions) + ")")
        dominated = "+".join(counts)
        pareto.cell(n, 5, f'=IF(COUNT(B{n}:D{n})<3,"N/A",IF({dominated}>0,"Dominated","Frontier"))')

    append_text(mapping, ("Seat", "Agent", "Model x Effort", "Lab", "Role Profile", "Fit", "Verdict", "Quota Pools", "Rationale"))
    for n, seat in enumerate(seats, 2):
        pair = key(seat)
        append_text(mapping, (
            seat["seat"], seat["agent"], models[pair]["label"], seat["lab"], seat["profile"], None,
            seat["verdict"], ", ".join(seat.get("quota_ids", [])), seat["reason"],
        ))
        col = get_column_letter(list(WEIGHTS).index(seat["profile"]) + 2)
        ref = f"'Role Scores'!{col}{by_pair[pair]}"
        mapping.cell(n, 6, f'=IF(ISNUMBER({ref}),{ref},"")').number_format = "0.0"

    quota_sheet = workbook.create_sheet("Subscription Evidence")
    quota_fields = ("id", "plan", "pool", "status", "as_of", "source", "note")
    append_text(quota_sheet, quota_fields)
    for item in quota:
        append_text(quota_sheet, [item[field] for field in quota_fields])

    if prior is not None:
        old_rows = append_observations(workbook.create_sheet("Prior Raw Scores"), prior)
        delta_sheet = workbook.create_sheet("Run-over-Run Delta")
        append_text(delta_sheet, ("Model", "Effort", "Benchmark", "Comparison", *METRICS, "Prior snapshot"))
        for n, (model, effort, benchmark, status, *_) in enumerate(changes, 2):
            append_text(delta_sheet, (model, effort, benchmark, status, *(None,) * len(METRICS), previous_label))
            if status.startswith("Comparable"):
                pair = model, effort, benchmark
                for column, letter in enumerate("FGHI", 5):
                    new = f"'Raw Scores'!{letter}{source_rows[pair]}"
                    old = f"'Prior Raw Scores'!{letter}{old_rows[pair]}"
                    delta_sheet.cell(n, column, f'=IF(COUNT({new},{old})=2,{new}-{old},"")')
                    delta_sheet.cell(n, column).number_format = "0.00;-0.00;0.00"

    provenance_sheet = workbook.create_sheet("Provenance")
    append_text(provenance_sheet, ("Field", "Value"))
    for row in provenance:
        append_text(provenance_sheet, row)
    append_text(provenance_sheet, ("Date and Time", "Agent", "Model", "Action", "Scope"))
    append_text(provenance_sheet, event)

    for sheet in workbook:
        sheet.freeze_panes = "B2"
        if sheet is not provenance_sheet:
            sheet.auto_filter.ref = sheet.dimensions
        for cell in sheet[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="233550")
        for column in sheet.columns:
            width = max(len(str(cell.value or "")) if cell.data_type != "f" else 12 for cell in column)
            sheet.column_dimensions[column[0].column_letter].width = min(64, max(11, width + 2))
        for row in sheet.iter_rows(min_row=2):
            for cell in row:
                if cell.data_type == "s" and len(cell.value or "") > 55:
                    cell.alignment = Alignment(wrap_text=True, vertical="top")
                    sheet.row_dimensions[cell.row].height = 30
    return workbook
