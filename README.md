# data-notebook

cedarkit 工具套件数据分析示例 Jupyter 笔记本。

## 环境准备

本项目使用 [uv](https://docs.astral.sh/uv/) 管理依赖。安装 uv 后，同步环境：

```bash
uv sync
```

`reki` 等未发布到 PyPI 的依赖通过本地可编辑安装提供，路径配置见 `pyproject.toml` 中的 `[tool.uv.sources]`。

各系统的 `param-set-*.ipynb` 使用公共参数库 v3 和独立 GRIB2 映射 v5。运行这些页时，Jupyter kernel 使用包含 `b6033df` 的本地 `reki` checkout，或安装打包了这两份资源的 `reki` wheel。

运行页首的准备单元格后，可独立运行每种查询方式的单元格。数据源只传 GRIB2 文件路径。示例展示 `parameter` 具名查询、GRIB2 原生键查询，以及适用的 ecCodes 短名或已登记的别名。每个查询单元格都核对报文序号和原始字节。`parameter` 接受规范名和稳定 ID，例如 `glw` 和 `cedarkit.glw.raw`。要素表中的 WGRIB2 名称若已登记为别名，也可作为 `parameter`，如 `APCP`。`glw`、`gsw`、`hfx` 可直接用要素名读取文件原值，`field.to_xarray()` 解码格点数据。

## 数据准备

示例笔记本使用本地数据目录 `data/` 中的数据文件（按系统分目录保存，每个系统目录含 `metadata.yaml` 数据信息说明），通过 `data_notebook.data.get_data_file` 获取文件路径。

首次构建前需手动从 CMADAAS 挂载目录下载数据：

```bash
uv run data-notebook data download cma-gfs
uv run data-notebook data download cma-meso-1km
uv run data-notebook data download cma-meso-3km
uv run data-notebook data download cma-tym
uv run data-notebook data download cma-geps --member 1
uv run data-notebook data download cma-reps --member 1
```

查看已下载的数据：

```bash
uv run data-notebook data list
```

CMA-GEPS 和 CMA-REPS 为集合预报系统，默认成员号为 1（对应 `-m001.grib2`），
可通过 `--member <编号>` 下载其他成员；非集合预报系统不支持该参数。

数据根目录默认为项目根下的 `data/`（见 `pyproject.toml` 中 `[tool.data-notebook.data]`），也可用环境变量 `DATA_NOTEBOOK_DATA_ROOT` 覆盖。`data/` 目录中除占位文件外均被 git 忽略。

## 编译

因为使用到 CEMC 业务系统数据产品，需要在 CMA-HPC2023-SC1 中编译。

构建文档（会自动执行 Jupyter 笔记本）：

```bash
uv run data-notebook build
```

跳过笔记本执行（使用已有输出）：

```bash
uv run data-notebook build --no-execute
```

强制重新执行所有笔记本：

```bash
uv run data-notebook build --all
```

清理构建目录：

```bash
uv run data-notebook clean
```

生成的网站放在 `docs/_build/html` 目录中。

## 浏览

启动本地 HTTP 预览服务器（自动选择端口）：

```bash
uv run data-notebook serve
```

使用 MyST 实时预览服务器（编辑即刷新）：

```bash
uv run data-notebook start
```

也可以使用旧式入口：

```bash
python tool/run_server.py
```

使用浏览器打开命令行输出的 URL 网址即可查看生成的文档网站。

## 脚本入口

`scripts/` 目录下保留了兼容旧工作流的包装脚本：

- `scripts/build_doc.sh`
- `scripts/run_doc_server.sh`
- `scripts/update_env.sh`

## CLI 完整帮助

```bash
uv run data-notebook --help
```

## License

Copyright &copy; 2024-2026, developers at CMA Earth System Modeling And Prediction Centre.

`data-notebook` is licensed under [Apache License, Version 2.0](./LICENSE).
