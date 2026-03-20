#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
短视频平台数据分析 - 主入口程序
整合数据处理、分析、可视化全流程
"""

import os
import sys
import argparse
import pandas as pd
from datetime import datetime

# 导入自定义模块
from data_processor import VideoDataProcessor
from visualization import VideoDataVisualizer


def create_sample_data(output_path: str = 'data/sample_data.csv'):
    """
    创建示例数据（用于测试）
    
    Args:
        output_path: 输出文件路径
    """
    import numpy as np
    
    print("正在生成示例数据...")
    
    np.random.seed(42)
    n_records = 10000
    
    # 生成日期范围
    dates = pd.date_range('2024-01-01', '2024-03-31', freq='h')
    
    data = {
        'user_id': [f'U{str(i).zfill(6)}' for i in np.random.randint(1, 5000, n_records)],
        'video_id': [f'V{str(i).zfill(6)}' for i in np.random.randint(1, 1000, n_records)],
        'watch_duration': np.random.exponential(30, n_records).clip(1, 300).astype(int),
        'is_completed': np.random.choice(['是', '否'], n_records, p=[0.3, 0.7]),
        'publish_date': np.random.choice(dates, n_records),
        'category': np.random.choice(['生活', '知识', '娱乐', '美食', '科技'], n_records),
        'video_duration': np.random.choice([15, 30, 45, 60, 90, 120, 180, 300], n_records)
    }
    
    df = pd.DataFrame(data)
    
    # 确保日期格式正确
    df['publish_date'] = pd.to_datetime(df['publish_date'])
    
    # 创建目录
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # 保存数据
    df.to_csv(output_path, index=False, encoding='utf-8-sig')
    print(f"示例数据已生成: {output_path}")
    print(f"共 {len(df)} 条记录")
    
    return df


def run_full_analysis(data_path: str, output_dir: str = 'output'):
    """
    运行完整的数据分析流程
    
    Args:
        data_path: 数据文件路径
        output_dir: 输出目录
    """
    print("=" * 60)
    print("短视频平台数据分析系统")
    print("=" * 60)
    
    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)
    
    # 初始化处理器
    processor = VideoDataProcessor(data_path)
    
    # 1. 加载数据
    print("\n【步骤1】加载数据...")
    processor.load_data()
    
    # 2. 数据清洗
    print("\n【步骤2】数据清洗（过滤无效观看）...")
    processor.filter_invalid_watch(min_duration=3, min_ratio=0.1)
    
    # 3. 类别分析
    print("\n【步骤3】类别分析...")
    category_stats = processor.analyze_by_category()
    print("\n各类别统计:")
    print(category_stats)
    category_stats.to_csv(f'{output_dir}/category_stats.csv', encoding='utf-8-sig')
    
    # 4. 趋势分析
    print("\n【步骤4】趋势分析...")
    daily_stats = processor.analyze_daily_trend()
    weekly_stats = processor.analyze_weekly_trend()
    print("\n每日趋势（前5行）:")
    print(daily_stats.head())
    daily_stats.to_csv(f'{output_dir}/daily_trend.csv', encoding='utf-8-sig')
    weekly_stats.to_csv(f'{output_dir}/weekly_trend.csv', encoding='utf-8-sig')
    
    # 5. 相关性分析
    print("\n【步骤5】时长与完播率相关性分析...")
    duration_stats = processor.analyze_duration_completion_correlation()
    correlation = processor.calculate_correlation()
    print("\n各时长区间统计:")
    print(duration_stats)
    print("\n相关系数:")
    for key, value in correlation.items():
        print(f"  {key}: {value}")
    duration_stats.to_csv(f'{output_dir}/duration_stats.csv', encoding='utf-8-sig')
    pd.DataFrame([correlation]).to_csv(f'{output_dir}/correlation.csv', 
                                        index=False, encoding='utf-8-sig')
    
    # 6. 可视化
    print("\n【步骤6】生成可视化图表...")
    visualizer = VideoDataVisualizer(processor)
    
    # 每日趋势图
    visualizer.plot_daily_trend_line(
        daily_stats, 
        save_path=f'{output_dir}/chart_daily_trend.png'
    )
    print("  ✓ 每日趋势图")
    
    # 类别完播率图
    visualizer.plot_category_completion_bar(
        category_stats,
        save_path=f'{output_dir}/chart_category_completion.png'
    )
    print("  ✓ 类别完播率图")
    
    # 周环比变化图
    visualizer.plot_week_over_week_change(
        weekly_stats,
        save_path=f'{output_dir}/chart_weekly_change.png'
    )
    print("  ✓ 周环比变化图")
    
    # 时长完播率热力图
    visualizer.plot_duration_completion_heatmap(
        duration_stats,
        save_path=f'{output_dir}/chart_duration_heatmap.png'
    )
    print("  ✓ 时长完播率热力图")
    
    # 综合仪表板
    visualizer.create_dashboard(
        daily_stats, category_stats, weekly_stats, duration_stats,
        save_path=f'{output_dir}/dashboard.png'
    )
    print("  ✓ 综合仪表板")
    
    # 7. 生成分析报告
    print("\n【步骤7】生成分析报告...")
    generate_report(processor, output_dir)
    
    print("\n" + "=" * 60)
    print(f"分析完成！所有结果已保存到: {output_dir}/")
    print("=" * 60)


def generate_report(processor: VideoDataProcessor, output_dir: str):
    """
    生成文字分析报告
    
    Args:
        processor: 数据处理器
        output_dir: 输出目录
    """
    category_stats = processor.analyze_by_category()
    daily_stats = processor.analyze_daily_trend()
    weekly_stats = processor.analyze_weekly_trend()
    duration_stats = processor.analyze_duration_completion_correlation()
    correlation = processor.calculate_correlation()
    
    report = f"""
# 短视频平台数据分析报告

生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 1. 数据概览

- 有效观看记录: {len(processor.valid_data)} 条
- 分析时间范围: {daily_stats.index.min()} 至 {daily_stats.index.max()}
- 视频类别数: {len(category_stats)} 个

## 2. 类别分析

| 类别 | 总观看次数 | 完播次数 | 完播率(%) | 平均观看时长(秒) |
|------|-----------|---------|----------|----------------|
"""
    
    for idx, row in category_stats.iterrows():
        report += f"| {idx} | {row['总观看次数']:.0f} | {row['完播次数']:.0f} | {row['完播率']:.2f} | {row['平均观看时长']:.2f} |\n"
    
    report += f"""

**关键发现:**
- 完播率最高的类别: {category_stats.index[0]} ({category_stats.iloc[0]['完播率']:.2f}%)
- 完播率最低的类别: {category_stats.index[-1]} ({category_stats.iloc[-1]['完播率']:.2f}%)

## 3. 趋势分析

- 总播放量: {daily_stats['播放量'].sum():.0f}
- 日均播放量: {daily_stats['播放量'].mean():.2f}
- 最高单日播放量: {daily_stats['播放量'].max():.0f} ({daily_stats['播放量'].idxmax()})

## 4. 时长与完播率关系

| 时长区间 | 观看次数 | 完播率(%) | 平均观看比例(%) |
|---------|---------|----------|----------------|
"""
    
    for idx, row in duration_stats.iterrows():
        report += f"| {idx} | {row['观看次数']:.0f} | {row['完播率']:.2f} | {row['观看比例']:.2f} |\n"
    
    report += f"""

**相关系数:**
- 皮尔逊相关系数: {correlation['pearson_correlation']}
- 斯皮尔曼相关系数: {correlation['spearman_correlation']}

## 5. 运营建议

1. **内容优化**: 重点提升完播率较低的类别内容质量
2. **时长控制**: 根据时长-完播率分析，优化视频长度
3. **发布策略**: 参考趋势分析，选择最佳发布时间

---
*报告由短视频数据分析系统自动生成*
"""
    
    report_path = f'{output_dir}/analysis_report.md'
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"  ✓ 分析报告: {report_path}")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='短视频平台数据分析工具')
    parser.add_argument('--data', '-d', type=str, default='data/sample_data.csv',
                       help='数据文件路径')
    parser.add_argument('--output', '-o', type=str, default='output',
                       help='输出目录')
    parser.add_argument('--sample', '-s', action='store_true',
                       help='生成示例数据并分析')
    
    args = parser.parse_args()
    
    # 生成示例数据
    if args.sample or not os.path.exists(args.data):
        if not os.path.exists(args.data):
            print(f"数据文件不存在: {args.data}")
            print("将自动生成示例数据...")
        create_sample_data(args.data)
    
    # 运行分析
    run_full_analysis(args.data, args.output)


if __name__ == '__main__':
    main()
