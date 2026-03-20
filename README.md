# 短视频平台数据分析系统

## 项目概述

本项目提供了一套完整的短视频平台数据分析解决方案，包括数据清洗、统计分析、可视化展示等功能。

## 功能模块

### 1. 数据处理
- **无效观看过滤**: 自动过滤观看时长<3秒或观看比例<10%的记录
- **数据转换**: 日期格式转换、类别编码等
- **统计计算**: 完播率、环比变化等核心指标

### 2. 分析维度
- **类别分析**: 按视频类别统计完播率、观看时长等
- **趋势分析**: 每日/每周播放量趋势及环比变化
- **相关性分析**: 视频时长与完播率的关系分析

### 3. 可视化
- 折线图：播放量趋势
- 堆叠柱状图：播放量构成
- 柱状图：类别对比
- 热力图：时长-完播率关系
- 综合仪表板

## 项目结构

```
shipin3/
├── sql/                          # SQL分析脚本
│   ├── 01_data_cleaning.sql      # 数据清洗
│   ├── 02_category_analysis.sql  # 类别分析
│   ├── 03_trend_analysis.sql     # 趋势分析
│   └── 04_correlation_analysis.sql # 相关性分析
├── python/                       # Python分析代码
│   ├── data_processor.py         # 数据处理模块
│   ├── visualization.py          # 可视化模块
│   └── main.py                   # 主入口程序
├── output/                       # 输出目录
├── requirements.txt              # 依赖包
└── README.md                     # 项目说明
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 运行分析

使用示例数据：
```bash
cd python
python main.py --sample
```

使用自己的数据：
```bash
python main.py --data path/to/your/data.csv --output path/to/output
```

### 3. 查看结果

分析结果将保存在 `output/` 目录下：
- `category_stats.csv` - 类别统计数据
- `daily_trend.csv` - 每日趋势数据
- `weekly_trend.csv` - 每周趋势数据
- `duration_stats.csv` - 时长统计数据
- `correlation.csv` - 相关系数
- `chart_*.png` - 各类图表
- `dashboard.png` - 综合仪表板
- `analysis_report.md` - 分析报告

## 数据格式

输入数据CSV应包含以下字段：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| user_id | string | 用户ID |
| video_id | string | 视频ID |
| watch_duration | int | 观看时长（秒） |
| is_completed | string | 完播状态（是/否） |
| publish_date | datetime | 发布时间 |
| category | string | 视频类别 |
| video_duration | int | 视频总时长（秒） |

## SQL使用说明

在数据库中执行SQL脚本：

```bash
# MySQL示例
mysql -u username -p database_name < sql/01_data_cleaning.sql
```

或按顺序执行所有脚本：
```bash
for sql_file in sql/*.sql; do
    mysql -u username -p database_name < "$sql_file"
done
```

## 核心算法

### 无效观看定义
```python
# 条件1：观看时长至少3秒
condition1 = watch_duration >= 3

# 条件2：完播 或 观看超过视频总时长的10%
condition2 = (is_completed == '是') or (watch_duration >= video_duration * 0.1)
```

### 完播率计算
```python
completion_rate = (完播次数 / 总观看次数) * 100%
```

### 周环比计算
```python
week_over_week = (本周播放量 - 上周播放量) / 上周播放量 * 100%
```

## 可视化说明

### 折线图
- **用途**: 展示播放量随时间的变化趋势
- **信息**: 可叠加完播率曲线，双轴展示
- **价值**: 识别趋势、周期、异常点

### 堆叠柱状图
- **用途**: 展示各类别播放量占比
- **信息**: 每周各类别的贡献比例
- **价值**: 了解内容结构，优化类别配比

## 运营建议

根据分析结果，可以制定以下策略：

1. **内容优化**: 提升低完播率类别的内容质量
2. **时长控制**: 根据时长-完播率关系优化视频长度
3. **发布时机**: 根据趋势分析选择最佳发布时间
4. **用户运营**: 针对高完播率内容加强推广

## 技术栈

- **Python**: 3.8+
- **Pandas**: 数据处理
- **Matplotlib/Seaborn**: 数据可视化
- **SciPy**: 统计分析
- **SQL**: 数据库查询

## 许可证

MIT License
