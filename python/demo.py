#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
短视频数据分析演示脚本
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

print("=" * 60)
print("短视频平台数据分析演示")
print("=" * 60)

# 1. 加载数据
print("\n【1】加载数据...")
df = pd.read_csv('data/sample_data.csv')
print(f"总记录数: {len(df)}")
print(f"\n数据预览:")
print(df.head())

# 2. 数据清洗
print("\n【2】数据清洗（过滤无效观看）...")
original_count = len(df)

# 过滤条件：观看时长>=3秒 且 (完播 或 观看>=10%)
df['is_completed_num'] = (df['is_completed'] == '是').astype(int)
df_valid = df[
    (df['watch_duration'] >= 3) &
    (
        (df['is_completed'] == '是') |
        (df['watch_duration'] >= df['video_duration'] * 0.1)
    )
].copy()

filtered_count = original_count - len(df_valid)
print(f"原始数据: {original_count} 条")
print(f"有效数据: {len(df_valid)} 条")
print(f"过滤数据: {filtered_count} 条 ({filtered_count/original_count*100:.2f}%)")

# 3. 类别分析
print("\n【3】类别分析...")
category_stats = df_valid.groupby('category').agg({
    'user_id': 'count',
    'is_completed_num': ['sum', 'mean'],
    'watch_duration': 'mean',
    'video_duration': 'mean'
}).round(2)

category_stats.columns = ['总观看次数', '完播次数', '完播率', '平均观看时长', '平均视频时长']
category_stats['完播率'] = (category_stats['完播率'] * 100).round(2)
category_stats = category_stats.sort_values('完播率', ascending=False)
print(category_stats)

# 4. 趋势分析
print("\n【4】趋势分析...")
df_valid['date'] = pd.to_datetime(df_valid['publish_date']).dt.date
daily_stats = df_valid.groupby('date').agg({
    'user_id': 'count',
    'is_completed_num': 'mean'
}).round(2)
daily_stats.columns = ['播放量', '完播率']
daily_stats['完播率'] = (daily_stats['完播率'] * 100).round(2)
print(f"日期范围: {daily_stats.index.min()} 至 {daily_stats.index.max()}")
print(f"日均播放量: {daily_stats['播放量'].mean():.0f}")
print(f"平均完播率: {daily_stats['完播率'].mean():.2f}%")

# 5. 时长与完播率相关性
print("\n【5】时长与完播率相关性分析...")
bins = [0, 15, 30, 60, 120, 300, float('inf')]
labels = ['0-15s', '15-30s', '30-60s', '60s-2min', '2-5min', '5min+']
df_valid['duration_bin'] = pd.cut(df_valid['video_duration'], bins=bins, labels=labels)

duration_stats = df_valid.groupby('duration_bin').agg({
    'video_id': 'count',
    'is_completed_num': 'mean',
    'watch_duration': 'mean'
}).round(2)
duration_stats.columns = ['观看次数', '完播率', '平均观看时长']
duration_stats['完播率'] = (duration_stats['完播率'] * 100).round(2)
print(duration_stats)

# 计算相关系数
from scipy.stats import pearsonr
corr, p_value = pearsonr(df_valid['video_duration'], df_valid['is_completed_num'])
print(f"\n皮尔逊相关系数: {corr:.4f}")
print(f"P值: {p_value:.4f}")

# 6. 生成可视化
print("\n【6】生成可视化图表...")
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# 图1: 类别完播率柱状图
ax1 = axes[0, 0]
bars = ax1.bar(category_stats.index, category_stats['完播率'], 
               color=['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7'])
ax1.set_title('各类别视频平均完播率', fontsize=12, fontweight='bold')
ax1.set_ylabel('完播率 (%)')
for bar in bars:
    height = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2., height,
             f'{height:.1f}%', ha='center', va='bottom')

# 图2: 每日播放量趋势
ax2 = axes[0, 1]
ax2.plot(daily_stats.index, daily_stats['播放量'], marker='o', color='#3498db')
ax2.set_title('每日播放量趋势', fontsize=12, fontweight='bold')
ax2.set_ylabel('播放量')
ax2.tick_params(axis='x', rotation=45)

# 图3: 时长区间完播率
ax3 = axes[1, 0]
ax3.bar(range(len(duration_stats)), duration_stats['完播率'], color='#9b59b6')
ax3.set_title('各时长区间完播率', fontsize=12, fontweight='bold')
ax3.set_ylabel('完播率 (%)')
ax3.set_xticks(range(len(duration_stats)))
ax3.set_xticklabels(duration_stats.index, rotation=45)

# 图4: 完播状态分布
ax4 = axes[1, 1]
completion_counts = df_valid['is_completed'].value_counts()
colors = ['#e74c3c', '#27ae60']
ax4.pie(completion_counts.values, labels=completion_counts.index, autopct='%1.1f%%',
        colors=colors, startangle=90)
ax4.set_title('完播状态分布', fontsize=12, fontweight='bold')

plt.tight_layout()
plt.savefig('output/demo_charts.png', dpi=150, bbox_inches='tight')
print("  ✓ 图表已保存: output/demo_charts.png")

# 7. 保存分析结果
print("\n【7】保存分析结果...")
category_stats.to_csv('output/category_analysis.csv', encoding='utf-8-sig')
daily_stats.to_csv('output/daily_trend.csv', encoding='utf-8-sig')
duration_stats.to_csv('output/duration_analysis.csv', encoding='utf-8-sig')
print("  ✓ category_analysis.csv")
print("  ✓ daily_trend.csv")
print("  ✓ duration_analysis.csv")

print("\n" + "=" * 60)
print("分析完成！")
print("=" * 60)
print(f"\n关键发现:")
print(f"1. 完播率最高的类别: {category_stats.index[0]} ({category_stats.iloc[0]['完播率']:.2f}%)")
print(f"2. 总播放量: {daily_stats['播放量'].sum():.0f}")
print(f"3. 平均完播率: {df_valid['is_completed_num'].mean()*100:.2f}%")
print(f"4. 视频时长与完播率相关系数: {corr:.4f} ({'负相关' if corr < 0 else '正相关'})")
