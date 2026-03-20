#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
短视频平台数据分析 - 可视化模块
功能：生成折线图、堆叠柱状图等可视化图表
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib import font_manager
import seaborn as sns
from typing import Optional, List, Tuple
import warnings
warnings.filterwarnings('ignore')

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 设置样式
sns.set_style("whitegrid")
plt.style.use('seaborn-v0_8-whitegrid')


class VideoDataVisualizer:
    """视频数据可视化器"""
    
    def __init__(self, data_processor=None):
        """
        初始化可视化器
        
        Args:
            data_processor: 数据处理器实例
        """
        self.processor = data_processor
        self.fig_size = (14, 6)
        self.colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD']
        
    def set_figure_style(self, figsize: Tuple[int, int] = None):
        """设置图表样式"""
        if figsize:
            self.fig_size = figsize
        plt.figure(figsize=self.fig_size)
        
    def plot_daily_trend_line(self, daily_stats: pd.DataFrame, 
                              save_path: str = None) -> plt.Figure:
        """
        绘制每日播放量趋势折线图
        
        Args:
            daily_stats: 每日统计数据
            save_path: 保存路径
            
        Returns:
            Figure: 图表对象
        """
        self.set_figure_style()
        
        # 主坐标轴 - 播放量
        fig, ax1 = plt.subplots(figsize=self.fig_size)
        
        ax1.plot(daily_stats.index, daily_stats['播放量'], 
                marker='o', linewidth=2.5, color='#3498db', 
                label='播放量', markersize=6)
        ax1.set_xlabel('日期', fontsize=12)
        ax1.set_ylabel('播放量', color='#3498db', fontsize=12)
        ax1.tick_params(axis='y', labelcolor='#3498db')
        ax1.grid(True, alpha=0.3)
        
        # 次坐标轴 - 完播率
        ax2 = ax1.twinx()
        ax2.plot(daily_stats.index, daily_stats['完播率'], 
                marker='s', linewidth=2.5, color='#e74c3c', 
                label='完播率', markersize=6)
        ax2.set_ylabel('完播率 (%)', color='#e74c3c', fontsize=12)
        ax2.tick_params(axis='y', labelcolor='#e74c3c')
        
        # 设置标题
        plt.title('每日播放量与完播率趋势', fontsize=16, fontweight='bold', pad=20)
        
        # 合并图例
        lines1, labels1 = ax1.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left')
        
        # 格式化x轴日期
        ax1.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
        ax1.xaxis.set_major_locator(mdates.DayLocator(interval=7))
        plt.xticks(rotation=45)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"图表已保存: {save_path}")
        
        return fig
    
    def plot_category_trend_line(self, data: pd.DataFrame,
                                  save_path: str = None) -> plt.Figure:
        """
        绘制各类别播放量趋势折线图
        
        Args:
            data: 包含日期、类别、播放量的数据
            save_path: 保存路径
            
        Returns:
            Figure: 图表对象
        """
        self.set_figure_style()
        
        # 数据透视
        pivot_data = data.pivot_table(
            index='date', 
            columns='category', 
            values='user_id', 
            aggfunc='count',
            fill_value=0
        )
        
        fig, ax = plt.subplots(figsize=self.fig_size)
        
        for i, category in enumerate(pivot_data.columns):
            ax.plot(pivot_data.index, pivot_data[category], 
                   marker='o', linewidth=2.5, label=category,
                   color=self.colors[i % len(self.colors)], markersize=5)
        
        ax.set_xlabel('日期', fontsize=12)
        ax.set_ylabel('播放量', fontsize=12)
        ax.set_title('各类别视频播放量趋势对比', fontsize=16, fontweight='bold', pad=20)
        ax.legend(loc='upper left', bbox_to_anchor=(1.02, 1))
        ax.grid(True, alpha=0.3)
        
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
        plt.xticks(rotation=45)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return fig
    
    def plot_weekly_stacked_bar(self, data: pd.DataFrame,
                                 save_path: str = None) -> plt.Figure:
        """
        绘制每周播放量堆叠柱状图
        
        Args:
            data: 包含周、类别、播放量的数据
            save_path: 保存路径
            
        Returns:
            Figure: 图表对象
        """
        self.set_figure_style()
        
        # 数据透视
        pivot_data = data.pivot_table(
            index='week',
            columns='category',
            values='user_id',
            aggfunc='count',
            fill_value=0
        )
        
        fig, ax = plt.subplots(figsize=self.fig_size)
        
        pivot_data.plot(kind='bar', stacked=True, ax=ax, 
                       color=self.colors[:len(pivot_data.columns)],
                       edgecolor='white', linewidth=0.5)
        
        ax.set_xlabel('周', fontsize=12)
        ax.set_ylabel('播放量', fontsize=12)
        ax.set_title('每周播放量构成（按类别）', fontsize=16, fontweight='bold', pad=20)
        ax.legend(title='视频类别', bbox_to_anchor=(1.05, 1), loc='upper left')
        
        # 添加数值标签
        for container in ax.containers:
            ax.bar_label(container, label_type='center', fontsize=8)
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return fig
    
    def plot_category_completion_bar(self, category_stats: pd.DataFrame,
                                      save_path: str = None) -> plt.Figure:
        """
        绘制各类别完播率对比柱状图
        
        Args:
            category_stats: 类别统计数据
            save_path: 保存路径
            
        Returns:
            Figure: 图表对象
        """
        self.set_figure_style((12, 6))
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        bars = ax.bar(category_stats.index, category_stats['完播率'],
                     color=self.colors[:len(category_stats)],
                     edgecolor='black', linewidth=1)
        
        # 添加数值标签
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.1f}%',
                   ha='center', va='bottom', fontsize=11, fontweight='bold')
        
        ax.set_xlabel('视频类别', fontsize=12)
        ax.set_ylabel('完播率 (%)', fontsize=12)
        ax.set_title('各类别视频平均完播率对比', fontsize=16, fontweight='bold', pad=20)
        ax.set_ylim(0, max(category_stats['完播率']) * 1.15)
        ax.grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return fig
    
    def plot_duration_completion_heatmap(self, data: pd.DataFrame,
                                          save_path: str = None) -> plt.Figure:
        """
        绘制时长-完播率热力图
        
        Args:
            data: 包含时长区间和完播率的数据
            save_path: 保存路径
            
        Returns:
            Figure: 图表对象
        """
        self.set_figure_style((10, 6))
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # 准备热力图数据
        heatmap_data = data[['完播率']].T
        
        sns.heatmap(heatmap_data, annot=True, fmt='.1f', cmap='YlOrRd',
                   cbar_kws={'label': '完播率 (%)'}, ax=ax)
        
        ax.set_xlabel('视频时长区间', fontsize=12)
        ax.set_title('视频时长与完播率关系热力图', fontsize=16, fontweight='bold', pad=20)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return fig
    
    def plot_week_over_week_change(self, weekly_stats: pd.DataFrame,
                                    save_path: str = None) -> plt.Figure:
        """
        绘制周环比变化图
        
        Args:
            weekly_stats: 每周统计数据
            save_path: 保存路径
            
        Returns:
            Figure: 图表对象
        """
        self.set_figure_style()
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10))
        
        # 上图：周播放量
        ax1.bar(weekly_stats.index, weekly_stats['播放量'],
               color='#3498db', alpha=0.7, edgecolor='black')
        ax1.plot(weekly_stats.index, weekly_stats['播放量'],
                marker='o', color='#2980b9', linewidth=2, markersize=8)
        ax1.set_ylabel('播放量', fontsize=12)
        ax1.set_title('每周播放量趋势', fontsize=14, fontweight='bold')
        ax1.grid(True, alpha=0.3, axis='y')
        
        # 添加数值标签
        for i, v in enumerate(weekly_stats['播放量']):
            ax1.text(i, v, f'{v:,.0f}', ha='center', va='bottom', fontsize=9)
        
        # 下图：周环比变化
        colors = ['#27ae60' if x >= 0 else '#e74c3c' 
                 for x in weekly_stats['周环比'].fillna(0)]
        ax2.bar(weekly_stats.index, weekly_stats['周环比'].fillna(0),
               color=colors, alpha=0.7, edgecolor='black')
        ax2.axhline(y=0, color='black', linestyle='-', linewidth=0.8)
        ax2.set_xlabel('周', fontsize=12)
        ax2.set_ylabel('周环比变化 (%)', fontsize=12)
        ax2.set_title('播放量周环比变化', fontsize=14, fontweight='bold')
        ax2.grid(True, alpha=0.3, axis='y')
        
        # 添加数值标签
        for i, v in enumerate(weekly_stats['周环比'].fillna(0)):
            if not np.isnan(v):
                ax2.text(i, v, f'{v:+.1f}%', ha='center', 
                        va='bottom' if v >= 0 else 'top', fontsize=9)
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return fig
    
    def create_dashboard(self, daily_stats: pd.DataFrame,
                        category_stats: pd.DataFrame,
                        weekly_stats: pd.DataFrame,
                        duration_stats: pd.DataFrame,
                        save_path: str = None) -> plt.Figure:
        """
        创建综合仪表板
        
        Args:
            daily_stats: 每日统计数据
            category_stats: 类别统计数据
            weekly_stats: 每周统计数据
            duration_stats: 时长统计数据
            save_path: 保存路径
            
        Returns:
            Figure: 图表对象
        """
        fig = plt.figure(figsize=(18, 12))
        
        # 创建子图布局
        gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)
        
        # 1. 每日趋势（大图）
        ax1 = fig.add_subplot(gs[0, :])
        ax1.plot(daily_stats.index, daily_stats['播放量'], 
                marker='o', linewidth=2, color='#3498db', label='播放量')
        ax1_twin = ax1.twinx()
        ax1_twin.plot(daily_stats.index, daily_stats['完播率'], 
                     marker='s', linewidth=2, color='#e74c3c', label='完播率')
        ax1.set_title('每日播放量与完播率趋势', fontsize=14, fontweight='bold')
        ax1.set_ylabel('播放量', color='#3498db')
        ax1_twin.set_ylabel('完播率 (%)', color='#e74c3c')
        ax1.grid(True, alpha=0.3)
        
        # 2. 类别完播率
        ax2 = fig.add_subplot(gs[1, 0])
        ax2.bar(category_stats.index, category_stats['完播率'],
               color=self.colors[:len(category_stats)])
        ax2.set_title('各类别完播率', fontsize=12, fontweight='bold')
        ax2.set_ylabel('完播率 (%)')
        ax2.tick_params(axis='x', rotation=45)
        
        # 3. 周播放量
        ax3 = fig.add_subplot(gs[1, 1])
        ax3.bar(weekly_stats.index, weekly_stats['播放量'],
               color='#2ecc71', alpha=0.7)
        ax3.set_title('每周播放量', fontsize=12, fontweight='bold')
        ax3.set_ylabel('播放量')
        ax3.tick_params(axis='x', rotation=45)
        
        # 4. 时长区间完播率
        ax4 = fig.add_subplot(gs[1, 2])
        ax4.bar(range(len(duration_stats)), duration_stats['完播率'],
               color='#9b59b6', alpha=0.7)
        ax4.set_title('各时长区间完播率', fontsize=12, fontweight='bold')
        ax4.set_ylabel('完播率 (%)')
        ax4.set_xticks(range(len(duration_stats)))
        ax4.set_xticklabels(duration_stats.index, rotation=45)
        
        # 5. 周环比变化
        ax5 = fig.add_subplot(gs[2, :2])
        colors = ['#27ae60' if x >= 0 else '#e74c3c' 
                 for x in weekly_stats['周环比'].fillna(0)]
        ax5.bar(weekly_stats.index, weekly_stats['周环比'].fillna(0),
               color=colors, alpha=0.7)
        ax5.axhline(y=0, color='black', linestyle='-', linewidth=0.8)
        ax5.set_title('播放量周环比变化', fontsize=12, fontweight='bold')
        ax5.set_ylabel('变化率 (%)')
        ax5.tick_params(axis='x', rotation=45)
        ax5.grid(True, alpha=0.3, axis='y')
        
        # 6. 关键指标卡片
        ax6 = fig.add_subplot(gs[2, 2])
        ax6.axis('off')
        
        total_plays = daily_stats['播放量'].sum()
        avg_completion = daily_stats['完播率'].mean()
        total_users = daily_stats['活跃用户数'].sum()
        
        metrics_text = f"""
        关键指标
        
        总播放量: {total_plays:,.0f}
        平均完播率: {avg_completion:.2f}%
        总活跃用户: {total_users:,.0f}
        数据天数: {len(daily_stats)} 天
        """
        
        ax6.text(0.1, 0.5, metrics_text, fontsize=12, 
                verticalalignment='center', family='monospace',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        plt.suptitle('短视频平台数据分析仪表板', fontsize=18, fontweight='bold', y=0.98)
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"仪表板已保存: {save_path}")
        
        return fig


# 使用示例
if __name__ == '__main__':
    # 创建示例数据
    dates = pd.date_range('2024-01-01', periods=30, freq='D')
    categories = ['生活', '知识', '娱乐', '美食', '科技']
    
    sample_data = []
    for date in dates:
        for cat in categories:
            plays = np.random.randint(100, 500)
            for _ in range(plays):
                sample_data.append({
                    'date': date,
                    'category': cat,
                    'user_id': np.random.randint(1, 1000),
                    'is_completed': '是' if np.random.random() > 0.7 else '否'
                })
    
    df = pd.DataFrame(sample_data)
    
    # 创建可视化器
    visualizer = VideoDataVisualizer()
    
    # 生成各类图表
    daily_stats = df.groupby('date').agg({
        'user_id': 'count',
        'is_completed': lambda x: (x == '是').mean() * 100
    }).rename(columns={'user_id': '播放量', 'is_completed': '完播率'})
    
    visualizer.plot_daily_trend_line(daily_stats, 'output/daily_trend.png')
    print("图表生成完成！")
