"""GRIB2 要素清单生成。

本模块基于 reki 现有的 GRIB reader 与要素注册表，扫描 GRIB2 文件中
的全部消息头，并返回一个用于展示的 pandas DataFrame。
"""

from __future__ import annotations

from pathlib import Path
from typing import Union

import pandas as pd
from reki import from_source
from reki.readers.grib.config import get_param_registry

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
    "单位",
    "层次类型",
    "层次",
    "统计类型",
    "时效",
    "数据类型",
    "网格类型",
]


def _get_level_info(field):
    """从字段坐标中识别层次类型与层次值。"""
    for coord_name in field.coords:
        if coord_name in _NON_LEVEL_COORDS:
            continue
        if field.coords[coord_name].size == 1:
            return coord_name, field.coords[coord_name].item()
    return None, None


def _get_grid_type(field):
    """根据经纬度坐标或 GRIB 属性判断网格类型。"""
    latitude = field.coords.get("latitude")
    longitude = field.coords.get("longitude")
    if latitude is not None and longitude is not None:
        if latitude.size > 1 and longitude.size > 1:
            return "regular_ll"
    return field.attrs.get("GRIB_gridType", "unknown")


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
        wgrib2 名、eccodes 名、GRIB key、单位、层次、统计类型、时效、
        数据类型与网格类型。
    """
    # GribReader 的懒扫描逐条读取消息头，但不解码数据段。
    reader = from_source("file", path=file_path)
    arrays = reader.sel(lazy=True)._scan_lazy_arrays(
        None, None, None, None, None, {}
    )
    if arrays is None:
        return pd.DataFrame(columns=_COLUMNS)

    param_registry = get_param_registry()
    rows = []
    for count, field in enumerate(arrays, start=1):
        attrs = field.attrs
        param_key = (
            attrs.get("GRIB_discipline"),
            attrs.get("GRIB_parameterCategory"),
            attrs.get("GRIB_parameterNumber"),
        )
        level_type, level = _get_level_info(field)
        rows.append(
            {
                "序号": count,
                "要素名": field.name,
                "wgrib2": attrs.get("wgrib2_name"),
                "eccodes": attrs.get("eccodes_name", "unknown"),
                "GRIB key": f"({param_key[0]}, {param_key[1]}, {param_key[2]})",
                "单位": param_registry.get(param_key, {}).get("unit") or "unknown",
                "层次类型": level_type,
                "层次": level,
                "统计类型": attrs.get("GRIB_stepType"),
                "时效": attrs.get("GRIB_stepRange"),
                "数据类型": attrs.get("GRIB_dataType"),
                "网格类型": _get_grid_type(field),
            }
        )

    return pd.DataFrame(rows, columns=_COLUMNS)


__all__ = ["get_grib2_inventory"]
