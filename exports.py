# FIDAT | Programmer: Amirreza Nemati Mansour
"""Export validated field inputs and unrounded feasible designs together."""
from pathlib import Path
from tempfile import TemporaryDirectory
import pandas as pd
from inputs import field_parameters


def destinations(filename, selected_filter):
    path = Path(filename)
    if path.suffix.lower() not in ('.csv', '.xlsx'):
        path = Path(filename + ('.xlsx' if '*.xlsx' in selected_filter else '.csv'))
    if path.suffix.lower() == '.xlsx':
        return [path]
    return [path, path.with_name(path.stem + '_inputs.csv'), path.with_name(path.stem + '_field.csv')]


def tables(calc):
    n, slope, q, width, req = field_parameters(calc.gui)
    model = calc.scenario.split(' | ', 1)[0]
    names = {'KOSTIAKOVLEWIS':'Kostiakov-Lewis', 'KOSTIAKOV':'Kostiakov', 'PHILIP':'Philip'}
    inputs = pd.DataFrame([
        ('Infiltration model', names.get(model, model), 'Not applicable'),
        ("Manning's roughness coefficient (n)", n, 's/m^(1/3)'),
        ('Longitudinal slope (S)', slope, 'm/m'),
        ('Furrow inflow rate (Q)', q, 'm³/min'),
        ('Furrow width (W)', width, 'm'),
        ('Net irrigation requirement', req, 'cm'),
        ('Tail target', calc.gui.tail_pct.value(), '%'),
        ('Target depth at the tail', calc.target, 'cm'),
        ('Minimum search length', calc.search_min, 'm'),
        ('Maximum search length', calc.search_max, 'm'),
        ('Search step', 1, 'm'),
        ('Missing field data marker', -1, 'Not applicable')], columns=['Parameter', 'Value', 'Unit'])
    field = pd.DataFrame(calc.get_table_data(), columns=[
        'Infiltration duration (min)', 'Cumulative infiltration (cm)', 'Distance (m)',
        'Advance time (min)', 'Recession time (min)'])
    results = pd.DataFrame(calc.optimization_output, columns=[
        'X (m)', 'Vn (m³)', 'Vdp (m³)', 'Vin (m³)', 'Vr (m³)', 'CU (%)',
        'AE (%)', 'TWR (%)', 'DPR (%)', 'WSE (%)'])
    results['Scenario'] = calc.scenario
    return {'Input Parameters': inputs, 'Field Data': field, 'Optimization Results': results}


def write_export(calc, paths):
    frames = tables(calc)
    # Prepare all files before replacing any existing data.
    with TemporaryDirectory(dir=paths[0].parent) as folder:
        staged = [Path(folder) / path.name for path in paths]
        if len(paths) == 1:
            from openpyxl.styles import Font, PatternFill
            from openpyxl.utils import get_column_letter
            with pd.ExcelWriter(staged[0], engine='openpyxl') as writer:
                for title, frame in frames.items():
                    frame.to_excel(writer, sheet_name=title, index=False)
                    sheet = writer.sheets[title]
                    sheet.freeze_panes = 'B2'
                    sheet.auto_filter.ref = sheet.dimensions
                    for i, cell in enumerate(sheet[1], 1):
                        cell.font = Font(bold=True, color='FFFFFF')
                        cell.fill = PatternFill('solid', fgColor='15566F')
                        width = max(len(cell.value) + 6, 22)
                        if cell.value == 'Parameter':
                            width = 40
                        elif cell.value == 'Scenario':
                            width = len(calc.scenario) + 5
                        sheet.column_dimensions[get_column_letter(i)].width = width
        else:
            for file, title in zip(staged, ('Optimization Results', 'Input Parameters', 'Field Data')):
                frames[title].to_csv(file, index=False, encoding='utf-8-sig')
        backups = {}
        written = []
        try:
            for i, (source, dest) in enumerate(zip(staged, paths)):
                if dest.exists():
                    if not dest.is_file():
                        raise IsADirectoryError(str(dest))
                    backup = Path(folder) / f'backup-{i}'
                    dest.replace(backup)
                    backups[dest] = backup
                source.replace(dest)
                written.append(dest)
        except OSError:
            for dest in written:
                dest.unlink(missing_ok=True)
            for dest, backup in backups.items():
                backup.replace(dest)
            raise
