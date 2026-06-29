# gupiao

A 股技术指标分析工具，面向免费日线行情数据与规则化买卖方案输出。

> 风险提示：本项目仅用于技术分析研究与编程示例，不构成任何投资建议。A 股市场存在涨跌停、停牌、流动性、政策与系统性风险，实盘前请自行验证。

## 功能

- 只接受 A 股股票代码：上交所、深交所、北交所常见代码段。
- 使用免费公开行情数据源：东方财富公开 K 线接口。
- 支持手工传入 OHLCV 日线数据，也支持按股票代码拉取日线数据。
- 计算常见技术指标：MA、EMA、MACD、RSI、KDJ、BOLL、成交量均线。
- 基于趋势、动能、量能和超买超卖信号输出买入、卖出或观望方案。

## 安装测试依赖

```bash
python -m pip install -r requirements.txt
```

## 数据格式

分析函数接受按日期升序排列的字典列表：

```python
[
    {
        "date": "2026-01-02",
        "open": 10.0,
        "high": 10.5,
        "low": 9.8,
        "close": 10.2,
        "volume": 120000,
    }
]
```

## 使用示例

```python
from gupiao import analyze_a_share

result = analyze_a_share("600000")
print(result.action)
print(result.confidence)
print(result.reasons)
print(result.risk_control)
```

也可以传入本地数据，避免访问网络：

```python
from gupiao import analyze_records

result = analyze_records("000001", records)
```




## Windows EXE 怎么获取

如果你不想安装 Python，也不想使用 Docker，可以用 GitHub Actions 自动生成 Windows 可执行文件：

1. 打开 GitHub 仓库页面。
2. 进入 `Actions`。
3. 选择 `Build Windows EXE`。
4. 点击 `Run workflow`。
5. 等构建完成后，在构建页面下载 artifact：`gupiao-windows-exe`。
6. 解压后得到 `gupiao.exe`。

下载后每天运行筛选：

```powershell
.\gupiao.exe --screen
```

只筛选买入候选：

```powershell
.\gupiao.exe --screen --action buy --max-results 20
```

快速验证时只扫描前 300 只股票：

```powershell
.\gupiao.exe --screen --action buy --max-codes 300 --max-results 20
```

如果你未来在 Windows 电脑上安装了 Python，也可以本地生成 exe：

```bat
scripts\build_windows_exe.bat
```

生成结果在：

```text
dist\gupiao.exe
```

## 没有 Python 环境怎么运行

如果你的电脑没有 Python，推荐安装 Docker Desktop，然后用容器运行本项目。

构建镜像：

```bash
docker build -t gupiao .
```

每天线上筛选买入、卖出和观望候选：

```bash
docker run --rm gupiao --screen
```

只筛选买入候选：

```bash
docker run --rm gupiao --screen --action buy --max-results 20
```

快速验证时只扫描前 300 只股票：

```bash
docker run --rm gupiao --screen --action buy --max-codes 300 --max-results 20
```

Windows 可以双击或在命令行运行：

```bat
scripts\run_screen.bat --action buy --max-results 20
```

macOS / Linux 可以运行：

```bash
./scripts/run_screen.sh --action buy --max-results 20
```

## CLI 使用

每天线上筛选买入、卖出和观望候选：

```bash
PYTHONPATH=src python -m gupiao.cli --screen
```

只筛选买入候选，并限制最多扫描 300 只股票用于快速验证：

```bash
PYTHONPATH=src python -m gupiao.cli --screen --action buy --max-codes 300 --max-results 20
```

使用免费行情源分析单只 A 股：

```bash
PYTHONPATH=src python -m gupiao.cli 600000
```

输出 JSON：

```bash
PYTHONPATH=src python -m gupiao.cli --screen --json
```

可选调试能力：如果你已有本地数据，也可以传入 CSV，字段必须包含 `date,open,high,low,close,volume`：

```bash
PYTHONPATH=src python -m gupiao.cli 000001 --csv ./daily.csv
```

## 免费行情数据说明

`fetch_daily_bars` 使用东方财富公开 K 线接口获取 A 股日线数据。该接口免费但非官方 SDK，可能存在频率限制、字段调整或临时不可用。生产环境建议增加缓存、重试、限流与数据校验。
