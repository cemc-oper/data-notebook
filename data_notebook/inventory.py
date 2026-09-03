"""GRIB2 要素清单生成。

本模块基于 reki 公开的元数据清单 API（``FieldList.ls``），扫描 GRIB2 文件中的
全部消息头（不解码数据段），并返回一个用于展示的 pandas DataFrame。
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional, Union

import pandas as pd
from reki import from_source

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

#: 从 ``FieldList.ls`` 取用的元数据列；后五列是 GRIB reader 放入 extra 的键。
#: 部分字段（如 GRAPES 专有要素）没有 wgrib2 短名，``ls`` 对缺失的
#: extra 键返回 NA，后续统一显示为 ``-``。
_LS_KEYS = (
    "index",
    "parameter",
    "cemc_name",
    "wgrib2_name",
    "level_type",
    "level",
    "step_type",
    "step",
    "time_range",
    "discipline",
    "parameterCategory",
    "parameterNumber",
)

#: reki 公开 API 将两个常见层次类型规范化为短名，清单展示沿用 ecCodes 原始名。
_LEVEL_TYPE_DISPLAY = {"pl": "isobaricInhPa", "sfc": "surface"}


def _element_name(record) -> str:
    """按 cemc > eccodes > wgrib2 > ``d_c_n`` 的优先级确定要素名。"""
    cemc_name = record["cemc_name"]
    if cemc_name is not None and not pd.isna(cemc_name):
        return cemc_name
    parameter = record["parameter"]
    if parameter and parameter != "unknown":
        return parameter
    wgrib2_name = record["wgrib2_name"]
    if wgrib2_name is not None and not pd.isna(wgrib2_name):
        return wgrib2_name
    return f"{record['discipline']}_{record['parameterCategory']}_{record['parameterNumber']}"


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
    fields = from_source("file", path=file_path).all()
    listing = fields.ls(_LS_KEYS)
    if listing.empty:
        return pd.DataFrame(columns=_COLUMNS)

    rows = []
    for _, record in listing.iterrows():
        eccodes_name = record["parameter"]
        if not eccodes_name or eccodes_name == "unknown":
            eccodes_name = "-"
        wgrib2_name = record["wgrib2_name"]
        if wgrib2_name is None or pd.isna(wgrib2_name):
            wgrib2_name = "-"
        level_type = record["level_type"]
        if level_type is not None and not pd.isna(level_type):
            level_type = _LEVEL_TYPE_DISPLAY.get(level_type, level_type)
        else:
            level_type = None
        rows.append(
            {
                "序号": int(record["index"]) + 1,
                "要素名": _element_name(record),
                "wgrib2": wgrib2_name,
                "eccodes": eccodes_name,
                "GRIB key": (
                    f"({record['discipline']}, {record['parameterCategory']}, "
                    f"{record['parameterNumber']})"
                ),
                "层次类型": level_type,
                "层次": record["level"],
                "统计类型": record["step_type"],
                "时效": _format_step(record["step"], record["time_range"]),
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
