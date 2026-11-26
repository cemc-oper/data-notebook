# data-notebook

cedarkit 工具套件数据分析示例 Jupyter 笔记本。

## 环境准备

本项目使用 [uv](https://docs.astral.sh/uv/) 管理依赖。安装 uv 后，同步环境：

```bash
uv sync
```

`reki` 等未发布到 PyPI 的依赖通过本地可编辑安装提供，路径配置见 `pyproject.toml` 中的 `[tool.uv.sources]`。

各系统的 `param-set-*.ipynb` 使用公共参数库 v3、独立 GRIB2 映射 v5 和 wgrib2 短名表。Jupyter kernel 使用包含三种名称解析的本地 `reki` checkout 或相应的 wheel。

运行页首的准备单元格后，可独立运行每种查询方式的单元格。数据源只传 GRIB2 文件路径。每种查询方式各展示一条报文，并核对所选报文的序号和原始字节。多层要素可以用不同层次演示各读法。`parameter=` 依次匹配 CedarKit 名称、别名或 ID、wgrib2 大写短名（如 `TMP`）、ecCodes `shortName`（如 `gh`）。重名时用 `cedarkit:`、`wgrib2:` 或 `eccodes:` 指定名称来源，例如 `wgrib2:APCP`。`glw`、`gsw`、`hfx` 可直接用要素名读取文件原值，`field.to_xarray()` 解码格点数据。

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
