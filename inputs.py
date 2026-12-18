# FIDAT | Programmer: Amirreza Nemati Mansour
"""Data contract shared by the loader, interactive edits and numerical calculations."""
from pathlib import Path
import numpy as np


def number(value, name):
    try:
        n = float(str(value).strip().replace('٫', '.').replace('−', '-'))
    except (ValueError, TypeError):
        raise ValueError(f'{name}: enter a number (decimal point, no units).') from None
    if not np.isfinite(n):
        raise ValueError(f'{name}: missing or non-finite number.')
    return n


def field_parameters(gui):
    values = []
    for k, name in zip('NSQWI', ('Manning n','Slope','Inflow','Width','Net requirement')):
        v = number(getattr(gui, 'input'+k+'_data').text(), name)
        if v <= 0:
            raise ValueError(f'{name} must be greater than zero.')
        values.append(v)
    return values


def observations(data):
    a = np.asarray(data, dtype=float)
    if a.ndim != 2 or a.shape[1] != 5:
        raise ValueError('Expected 5 columns: t (min), I (cm), x (m), advance (min), recession (min).')
    if not np.isfinite(a).all():
        i, j = np.argwhere(~np.isfinite(a))[0]+1
        raise ValueError(f'Row {i}, column {j}: missing or non-finite value.')
    # Two independent series. Missing blocks must be explicit, never invented zeros.
    no_i = (a[:,:2] == -1).all(axis=1)
    no_x = (a[:,2:] == -1).all(axis=1)
    bad = (no_i & no_x) | (~no_i & (a[:,:2]<0).any(axis=1)) | (~no_x & (a[:,2:]<0).any(axis=1))
    if bad.any():
        raise ValueError(f'Row {np.flatnonzero(bad)[0]+1}: use nonnegative numbers; -1 only for an entire missing pair or triple.')
    t, depth = a[~no_i,:2].T
    x, advance, recession = a[~no_x,2:].T
    if len(t)<2 or (t>0).sum()<2 or np.any(np.diff(t)<=0):
        raise ValueError('Infiltration times must increase strictly with at least two positive times.')
    if (t[0]==0 and depth[0]!=0) or depth[-1]<=0 or np.any(np.diff(depth)<0):
        raise ValueError('Cumulative infiltration must be nondecreasing, zero at t=0 and positive at the end.')
    if len(x)<3 or x[0]!=0 or np.any(np.diff(x)<=0):
        raise ValueError('Use at least three stations starting at x=0 in strictly increasing order.')
    if advance[0]!=0 or np.any(np.diff(advance)<0) or np.unique(advance[advance>0]).size<2:
        raise ValueError('Advance must start at zero, not decrease and have two distinct positive values for Walker.')
    relative = recession-recession[0]
    if np.any(relative[1:]<0) or np.unique(relative[relative>0]).size<2:
        raise ValueError('Walker needs two distinct positive recession offsets; head recession must be earliest.')
    return t, depth, x, advance, recession


def load_data(filename):
    import pandas as pd
    suffix = Path(filename).suffix.lower()
    if suffix in ('.xlsx','.xls'):
        raw = pd.read_excel(filename, header=None, dtype=str, keep_default_na=False)
    elif suffix == '.csv':
        raw = pd.read_csv(filename, header=None, dtype=str, encoding='utf-8-sig', keep_default_na=False)
    else:
        raw = pd.read_csv(filename, header=None, dtype=str, sep=r'\s+', encoding='utf-8-sig',
                          comment='#', keep_default_na=False)
    if raw.shape[1] != 5:
        raise ValueError('Use five columns with no header. TXT/DAT: whitespace. CSV: commas.')
    a = np.array([[number(v, f'Row {i}, column {j}') for j,v in enumerate(row,1)]
                  for i,row in enumerate(raw.values,1)],dtype=float)
    observations(a)
    return a
