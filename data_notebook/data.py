"""本地数据管理：从 CMADAAS 下载数据到本地目录，并维护 metadata.yaml。

数据按系统分目录保存在项目根的 ``data/`` 目录下::

    data/
    ├── cma-gfs/
    │   ├── metadata.yaml
    │   └── grib2/orig/gmf.gra.2026072500024.grb2
    └── cma-meso-1km/
        ├── metadata.yaml
        └── grib2/orig/Z_NAFP_C_BABJ_..._02400.grb2

Notebook 通过 :func:`get_data_file` 从 ``metadata.yaml`` 中获取
数据文件路径；数据下载为手动操作，使用 CLI
``data-notebook data download <system>`` 完成。
"""

from __future__ import annotations

import logging
import os
import shutil
import subprocess
import tomllib
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional, Union

import yaml

from data_notebook.config import ProjectError, find_project_root

logger = logging.getLogger(__name__)

#: 每个系统目录中的数据信息说明文件名
METADATA_FILE_NAME = "metadata.yaml"

#: 数据根目录环境变量
DATA_ROOT_ENV_VAR = "DATA_NOTEBOOK_DATA_ROOT"

#: 已知系统的下载配置注册表
SYSTEMS: Dict[str, Dict[str, Any]] = {
    "cma-gfs": {
        "data_type": "cma_gfs_gmf/grib2/orig",
        "description": "CMA-GFS 全球模式原始分辨率 GRIB2 产品",
    },
    "cma-meso-1km": {
        "data_type": "cma_meso_1km/grib2/orig",
        "description": "CMA-MESO 1km 区域模式 GRIB2 产品",
    },
    "cma-meso-3km": {
        "data_type": "cma_meso_3km/grib2/orig",
        "description": "CMA-MESO 3km 区域快速更新循环模式 GRIB2 产品",
    },
    "cma-tym": {
        "data_type": "cma_tym/grib2/orig",
        "description": "CMA-TYM 区域台风模式 GRIB2 产品",
    },
    "cma-geps": {
        "data_type": "cma_geps/grib2/orig",
        "description": "CMA-GEPS 全球集合预报 GRIB2 产品",
        "default_member": 1,
    },
    "cma-reps": {
        "data_type": "cma_reps/grib2/orig",
        "description": "CMA-REPS 区域集合预报 GRIB2 产品",
        "default_member": 1,
    },
}


class DataError(Exception):
    """Raised when local dataset or its metadata is missing or invalid."""


def get_data_root() -> Path:
    """返回本地数据根目录。

    解析优先级：

    1. 环境变量 ``DATA_NOTEBOOK_DATA_ROOT``
    2. ``pyproject.toml`` 中 ``[tool.data-notebook.data]`` 的 ``data_dir``
       （相对路径基于项目根目录，默认 ``data``）
    """
    env_value = os.environ.get(DATA_ROOT_ENV_VAR)
    if env_value:
        return Path(env_value).expanduser().resolve()

    root = find_project_root()
    data_dir: Union[str, Path] = "data"
    pyproject = root / "pyproject.toml"
    try:
        config = tomllib.loads(pyproject.read_text(encoding="utf-8"))
        data_dir = (
            config.get("tool", {})
            .get("data-notebook", {})
            .get("data", {})
            .get("data_dir", "data")
        )
    except Exception as exc:
        logger.warning("Using default data dir; failed to read %s: %s", pyproject, exc)

    path = Path(data_dir)
    if path.is_absolute():
        return path
    return (root / path).resolve()


def get_system_dir(system: str, data_root: Optional[Path] = None) -> Path:
    """返回指定系统的数据目录（不要求存在）。"""
    root = data_root if data_root is not None else get_data_root()
    return root / system


def load_metadata(system: str, data_root: Optional[Path] = None) -> Dict[str, Any]:
    """读取 ``data/<system>/metadata.yaml`` 并返回其内容。

    Raises
    ------
    DataError
        元信息文件缺失或内容不合法时抛出，错误信息中附带下载提示。
    """
    system_dir = get_system_dir(system, data_root)
    metadata_path = system_dir / METADATA_FILE_NAME
    if not metadata_path.exists():
        raise DataError(
            f"数据元信息文件不存在: {metadata_path}\n"
            f"请先下载数据: uv run data-notebook data download {system}"
        )

    metadata = yaml.safe_load(metadata_path.read_text(encoding="utf-8"))
    if not isinstance(metadata, dict) or not metadata.get("files"):
        raise DataError(f"数据元信息文件内容不合法（缺少 files 字段）: {metadata_path}")
    return metadata


def get_data_file(
        system: str,
        index: int = 0,
        data_root: Optional[Path] = None,
) -> Path:
    """从 ``data/<system>/metadata.yaml`` 中获取数据文件路径。

    Parameters
    ----------
    system
        系统标识，即 ``data/`` 下的目录名，如 ``cma-gfs``。
    index
        文件序号，对应 metadata.yaml 中 ``files`` 列表的下标，默认 0。
    data_root
        数据根目录。默认使用 :func:`get_data_root` 的解析结果。

    Returns
    -------
    Path
        数据文件的绝对路径。

    Raises
    ------
    DataError
        元信息缺失、序号越界或文件不存在时抛出。
    """
    system_dir = get_system_dir(system, data_root)
    metadata = load_metadata(system, data_root)

    files = metadata["files"]
    if not 0 <= index < len(files):
        raise DataError(
            f"文件序号越界: index={index}, "
            f"{system_dir / METADATA_FILE_NAME} 中共有 {len(files)} 个文件"
        )

    file_path = (system_dir / files[index]["path"]).resolve()
    if not file_path.exists():
        raise DataError(
            f"数据文件不存在: {file_path}\n"
            f"请重新下载数据: uv run data-notebook data download {system}"
        )
    return file_path


def _copy_file(source: Path, target: Path) -> None:
    """Copy a file, falling back to cp for FUSE mounts with read limits."""
    try:
        with source.open("rb") as src, target.open("wb") as dst:
            shutil.copyfileobj(src, dst, length=1024 * 1024)
    except OSError:
        subprocess.run(["cp", "--reflink=never", str(source), str(target)], check=True)
    shutil.copystat(source, target)


def download_dataset(
        system: str,
        start_time: Optional[str] = None,
        forecast_time: str = "24h",
        storage_base: str = "/CMADAAS",
        data_class: str = "cmadaas",
        data_root: Optional[Path] = None,
        force: bool = False,
        member: Optional[int] = None,
) -> Path:
    """从 CMADAAS 目录下载指定系统的数据文件到本地数据目录。

    使用 ``reki.data_finder.find_local_file`` 定位文件，复制到
    ``data/<system>/`` 下，并生成 ``metadata.yaml``。

    Parameters
    ----------
    system
        系统标识，须存在于 :data:`SYSTEMS` 注册表中。
    start_time
        起报时次，``YYYYMMDDHH`` 格式字符串。默认为当前 UTC 时间
        向前取整天再减 2 天。
    forecast_time
        预报时效，如 ``24h``。
    storage_base
        CMADAAS 挂载点根目录。
    data_class
        reki 数据类别。
    data_root
        数据根目录。默认使用 :func:`get_data_root` 的解析结果。
    force
        为 True 时覆盖已存在的同名文件。
    member
        集合成员号，仅集合预报系统支持。默认使用 :data:`SYSTEMS` 注册表中
        的 ``default_member``（CMA-GEPS、CMA-REPS 为 1）；对无成员系统传入
        该参数时报错。

    Returns
    -------
    Path
        下载后的本地文件路径。

    Raises
    ------
    DataError
        系统未注册或在 CMADAAS 上找不到文件时抛出。
    """
    if system not in SYSTEMS:
        known = ", ".join(sorted(SYSTEMS))
        raise DataError(f"未注册的系统: {system}（已知系统: {known}）")

    if start_time is None:
        import pandas as pd

        base_date = (
            pd.Timestamp.now("UTC").floor(freq="D") - pd.Timedelta(days=2)
        ).strftime("%Y%m%d")
        start_hour = "06" if system == "cma-reps" else "00"
        start_time = f"{base_date}{start_hour}"

    registry = SYSTEMS[system]
    data_type = registry["data_type"]
    default_member = registry.get("default_member")

    if member is not None and default_member is None:
        raise DataError(f"系统 {system} 不支持成员参数（member）")
    if member is None:
        member = default_member

    from reki.data_finder import find_local_file

    logger.info(
        "Locating %s file: data_type=%s, start_time=%s, forecast_time=%s, member=%s",
        system, data_type, start_time, forecast_time, member,
    )
    find_kwargs = {
        "start_time": start_time,
        "forecast_time": forecast_time,
        "data_class": data_class,
        "storage_base": storage_base,
    }
    if member is not None:
        find_kwargs["number"] = member
    source_path = find_local_file(
        data_type,
        **find_kwargs,
    )
    if source_path is None:
        member_text = f", member={member}" if member is not None else ""
        raise DataError(
            f"在 CMADAAS 上找不到数据文件: data_type={data_type}, "
            f"start_time={start_time}, forecast_time={forecast_time}, "
            f"storage_base={storage_base}{member_text}"
        )
    source_path = Path(source_path)

    system_dir = get_system_dir(system, data_root)
    # 按 data_type 末两级（如 grib2/orig）建立子目录
    relative_dir = Path(*Path(data_type).parts[-2:])
    target_dir = system_dir / relative_dir
    target_dir.mkdir(parents=True, exist_ok=True)
    target_path = target_dir / source_path.name

    if target_path.exists() and not force:
        logger.info("File already exists, skipping copy: %s", target_path)
    else:
        logger.info("Copying %s -> %s", source_path, target_path)
        _copy_file(source_path, target_path)

    metadata = {
        "system": system,
        "description": registry.get("description", ""),
        "data_type": data_type,
        "source": {
            "data_class": data_class,
            "storage_base": storage_base,
        },
        "query": {
            "start_time": str(start_time),
            "forecast_time": str(forecast_time),
            **({"member": member} if member is not None else {}),
        },
        "downloaded_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "files": [
            {
                "path": str(target_path.relative_to(system_dir)),
                "source_path": str(source_path),
                "size": target_path.stat().st_size,
            }
        ],
    }
    metadata_path = system_dir / METADATA_FILE_NAME
    metadata_path.write_text(
        yaml.safe_dump(metadata, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )
    logger.info("Metadata written: %s", metadata_path)
    return target_path


def list_datasets(data_root: Optional[Path] = None) -> Dict[str, Dict[str, Any]]:
    """列出数据根目录下所有具有 metadata.yaml 的系统及其元信息。"""
    root = data_root if data_root is not None else get_data_root()
    datasets: Dict[str, Dict[str, Any]] = {}
    if not root.exists():
        return datasets
    for metadata_path in sorted(root.glob(f"*/{METADATA_FILE_NAME}")):
        try:
            metadata = yaml.safe_load(metadata_path.read_text(encoding="utf-8"))
        except Exception as exc:
            logger.warning("Failed to parse %s: %s", metadata_path, exc)
            continue
        if isinstance(metadata, dict):
            datasets[metadata_path.parent.name] = metadata
    return datasets
