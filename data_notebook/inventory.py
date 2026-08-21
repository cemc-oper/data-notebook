"""GRIB2 要素清单生成。

本模块基于 reki 现有的 GRIB reader 与要素注册表，扫描 GRIB2 文件中
的全部消息头，并返回一个用于展示的 pandas DataFrame。
"""

from __future__ import annotations

from pathlib import Path
from typing import Union

import pandas as pd
from reki import from_source

#: 永远不作为层次坐标的公共坐标。
_NON_LEVEL_COORDS = frozenset(
    {"time", "step", "valid_time", "latitude", "longitude", "number"}
)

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


def _get_level_info(field):
    """从字段坐标中识别层次类型与层次值。"""
    for coord_name in field.coords:
        if coord_name in _NON_LEVEL_COORDS:
            continue
        if field.coords[coord_name].size == 1:
            return coord_name, field.coords[coord_name].item()
    return None, None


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
    """    # GribReader 的懒扫描逐条读取消息头，但不解码数据段。
    reader = from_source("file", path=file_path)
    arrays = reader.sel(lazy=True)._scan_lazy_arrays(
        None, None, None, None, None, {}
    )
    if arrays is None:
        return pd.DataFrame(columns=_COLUMNS)

    rows = []
    for count, field in enumerate(arrays, start=1):
        attrs = field.attrs
        param_key = (
            attrs.get("GRIB_discipline"),
            attrs.get("GRIB_parameterCategory"),
            attrs.get("GRIB_parameterNumber"),
        )
        level_type, level = _get_level_info(field)
        wgrib2_name = attrs.get("wgrib2_name") or "-"
        eccodes_name = attrs.get("eccodes_name") or "-"
        if eccodes_name == "unknown":
            eccodes_name = "-"
        rows.append(
            {
                "序号": count,
                "要素名": field.name,
                "wgrib2": wgrib2_name,
                "eccodes": eccodes_name,
                "GRIB key": f"({param_key[0]}, {param_key[1]}, {param_key[2]})",
                "层次类型": level_type,
                "层次": level,
                "统计类型": attrs.get("GRIB_stepType"),
                "时效": attrs.get("GRIB_stepRange"),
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
