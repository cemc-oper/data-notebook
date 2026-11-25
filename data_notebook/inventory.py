"""GRIB2 要素清单生成。

本模块用 reki 的 GRIB2 报头迭代器和 ecCodes 生成清单。展示名称来自
CEMC 要素表和 ecCodes 报头，网格值保留在原文件中。
"""

from __future__ import annotations

from contextlib import closing
from pathlib import Path
from typing import Optional, Union

import eccodes
import pandas as pd
from reki.grib_io import iter_grib2_headers
from reki.grib_names import get_wgrib2_name
from reki.readers.grib._header_metadata import time_metadata_from_message

from ._grib_labels import GRIB_LABELS

_COLUMNS = [
    "序号",
    "要素名",
    "wgrib2",
    "eccodes",
    "GRIB key",
    "层次类型",
    "层次",
    "统计类型",
    "时效",
]

def _get(message, key, value_type=None):
    try:
        return eccodes.codes_get(message, key, value_type)
    except (eccodes.KeyValueNotFoundError, eccodes.WrongTypeError):
        return None


def _fixed_surface(message, end):
    surface_type = _get(message, f"typeOf{end}FixedSurface", int)
    if surface_type is None or surface_type == 255:
        return None, None
    scale_key = f"scaleFactorOf{end}FixedSurface"
    value_key = f"scaledValueOf{end}FixedSurface"
    scale = _get(message, scale_key)
    value = _get(message, value_key)
    if scale is None or value is None or any(
        eccodes.codes_is_missing(message, key) for key in (scale_key, value_key)
    ):
        return surface_type, None
    level = value * 10.0 ** -scale
    return surface_type, level / 100 if surface_type == 100 else level


def _display_names(message, triple, step_type, time_range):
    cemc, _, variants = GRIB_LABELS.get(triple, (None, None, ()))
    wgrib2 = get_wgrib2_name(message)
    if variants:
        first_type, first_level = _fixed_surface(message, "First")
        second_type, second_level = _fixed_surface(message, "Second")
        facts = {
            "first_level_type": first_type,
            "first_level": first_level,
            "second_level_type": second_type,
            "second_level": second_level,
            "stepType": step_type,
            "time_range_hours": time_range / pd.Timedelta(hours=1) if time_range is not None else None,
        }
        for conditions, label in variants:
            if all(expected is None or facts[key] == expected for key, expected in conditions.items()):
                cemc = label
                break
    short_name = _get(message, "shortName")
    if short_name == "unknown":
        short_name = None
    display = cemc or short_name or wgrib2 or "_".join(map(str, triple))
    return display, wgrib2 or "-", short_name or "-"


def _format_hours(value: pd.Timedelta) -> str:
    hours = value.total_seconds() / 3600
    return str(int(hours)) if hours == int(hours) else str(hours)


def _format_step(step, time_range) -> Optional[str]:
    """将时效格式化为 ecCodes ``stepRange`` 风格的小时数字符串。

    累积/平均等带统计区间的字段显示为 ``起始-结束``（如 ``0-24``），
    瞬时场只显示结束时效（如 ``24``）。
    """
    if step is None or pd.isna(step):
        return None
    if time_range is not None and not pd.isna(time_range) and time_range > pd.Timedelta(0):
        return f"{_format_hours(step - time_range)}-{_format_hours(step)}"
    return _format_hours(step)


def get_grib2_inventory(file_path: Union[str, Path]) -> pd.DataFrame:
    """列出 GRIB2 文件中的全部要素清单。

    Parameters
    ----------
    file_path
        GRIB2 文件路径。

    Returns
    -------
    pandas.DataFrame
        按文件中的消息顺序排列的要素清单，包含序号、要素名、
        wgrib2 名、eccodes 名、GRIB key、层次、统计类型与时效。
    """
    rows = []
    with closing(iter_grib2_headers(file_path)) as headers:
        for header in headers:
            message = header.handle
            triple = tuple(_get(message, key) for key in ("discipline", "parameterCategory", "parameterNumber"))
            step_type = _get(message, "stepType")
            time = time_metadata_from_message(message)
            name, wgrib2_name, eccodes_name = _display_names(message, triple, step_type, time["time_range"])
            rows.append(
                {
                    "序号": header.ordinal + 1,
                    "要素名": name,
                    "wgrib2": wgrib2_name,
                    "eccodes": eccodes_name,
                    "GRIB key": str(triple),
                    "层次类型": _get(message, "typeOfLevel"),
                    "层次": _get(message, "level"),
                    "统计类型": step_type,
                    "时效": _format_step(time["step"], time["time_range"]),
                }
            )

    return pd.DataFrame(rows, columns=_COLUMNS)


#: 合并时的分组键：除“序号”“层次”外的全部列。
_MERGE_KEY_COLUMNS = [c for c in _COLUMNS if c not in ("序号", "层次")]


def _format_level(level) -> str:
    """格式化单个层次值，整数型数值不带小数点。"""
    if level is None or (isinstance(level, float) and pd.isna(level)):
        return "-"
    if isinstance(level, (int, float)) and float(level).is_integer():
        return str(int(level))
    return str(level)


def merge_inventory_levels(inventory: pd.DataFrame) -> pd.DataFrame:
    """合并清单中相邻的同要素不同层次条目。

    以除“序号”“层次”外的全部列（要素名、wgrib2、eccodes、GRIB key、
    层次类型、统计类型、时效）为合并键，仅合并文件中**连续相邻**的行，
    保持消息的原始顺序。层次为空的地面场条目不参与合并。

    - 序号：合并范围显示 ``首-尾``（如 ``12-42``），单行保持原数字；
    - 层次：按出现顺序列出全部层次，如 ``1000, 975, 950, ...``。

    Parameters
    ----------
    inventory
        :func:`get_grib2_inventory` 返回的要素清单。

    Returns
    -------
    pandas.DataFrame
        列结构不变的合并后清单。
    """
    if inventory.empty:
        return inventory.copy()

    df = inventory
    # 相邻分组：合并键发生变化（或层次为空）时组号 +1，
    # 因此只合并连续段，不跨段合并同名要素。
    keys = df[_MERGE_KEY_COLUMNS].astype(str)
    changed = keys.ne(keys.shift()).any(axis=1)
    changed |= df["层次"].isna()
    group_id = changed.cumsum()

    rows = []
    for _, group in df.groupby(group_id, sort=False):
        first = group.iloc[0].copy()
        first_no = group["序号"].iloc[0]
        last_no = group["序号"].iloc[-1]
        first["序号"] = str(first_no) if first_no == last_no else f"{first_no}-{last_no}"
        first["层次"] = ", ".join(_format_level(v) for v in group["层次"])
        rows.append(first)

    return pd.DataFrame(rows, columns=_COLUMNS).reset_index(drop=True)


__all__ = ["get_grib2_inventory", "merge_inventory_levels"]
