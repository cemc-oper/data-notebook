# 本地数据目录

本目录保存示例笔记本使用的数据文件，按系统分目录存放，每个系统目录中包含
`metadata.yaml` 数据信息说明文档。Notebook 通过
`data_notebook.data.get_data_file("<system>")` 获取数据文件路径。

除本文件外，本目录中的内容均被 git 忽略。

下载数据（手动执行）：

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

数据根目录可用环境变量 `DATA_NOTEBOOK_DATA_ROOT` 覆盖。
