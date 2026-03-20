#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
短视频平台数据分析 - 数据处理模块
功能：数据清洗、转换、基础统计分析
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Tuple, Dict, List
import warnings
warnings.filterwarnings('ignore')


class VideoDataProcessor:
    """视频观看数据处理器"""
    
    def __init__(self, data_path: str = None):
        """
        初始化处理器
        
        Args:
            data_path: 数据文件路径（CSV格式）
        """
        self.raw_data = None
        self.valid_data = None
        self.data_path = data_path
        
    def load_data(self, data_path: str = None) -> pd.DataFrame:
        """
        加载原始数据
        
        Args:
            data_path: 数据文件路径
            
        Returns:
            DataFrame: 原始数据
        """
        path = data_path or self.data_path
        if not path:
            raise ValueError("请提供数据文件路径")
            
        self.raw_data = pd.read_csv(path)
        print(f"数据加载完成，共 {len(self.raw_data)} 条记录")
        return self.raw_data
    
    def filter_invalid_watch(self, df: pd.DataFrame = None, 
                            min_duration: int = 3,
                            min_ratio: float = 0.1) -> pd.DataFrame:
        """
        过滤无效观看数据
        
        无效观看定义：
        1. 观看时长 < 3秒
        2. 未完播 且 观看时长 < 视频总时长 * 10%
        
        Args:
            df: 输入数据框
            min_duration: 最小观看时长（秒）
            min_ratio: 最小观看比例
            
        Returns:
            DataFrame: 过滤后的有效数据
        """
        data = df if df is not None else self.raw_data
        if data is None:
            raise ValueError("请先加载数据")
        
        original_count = len(data)
        
        # 条件1：观看时长至少3秒
        condition1 = data['watch_duration'] >= min_duration
        
        # 条件2：完播 或 观看超过视频总时长的10%
        condition2 = (data['is_completed'] == '是') | \
                     (data['watch_duration'] >= data['video_duration'] * min_ratio)
        
        self.valid_data = data[condition1 & condition2].copy()
        
        filtered_count = original_count - len(self.valid_data)
        print(f"数据过滤完成：")
        print(f"  原始数据：{original_count} 条")
        print(f"  有效数据：{len(self.valid_data)} 条")
        print(f"  过滤数据：{filtered_count} 条 ({filtered_count/original_count*100:.2f}%)")
        
        return self.valid_data
    
    def analyze_by_category(self) -> pd.DataFrame:
        """
        按类别聚合分析
        
        Returns:
            DataFrame: 各类别统计指标
        """
        if self.valid_data is None:
            raise ValueError("请先过滤数据")
        
        # 转换完播状态为数值
        self.valid_data['is_completed_num'] = \
            (self.valid_data['is_completed'] == '是').astype(int)
        
        category_stats = self.valid_data.groupby('category').agg({
            'user_id': 'count',  # 总观看次数
            'is_completed_num': ['sum', 'mean'],  # 完播次数、完播率
            'watch_duration': 'mean',  # 平均观看时长
            'video_duration': 'mean'  # 平均视频时长
        }).round(2)
        
        # 展平列名
        category_stats.columns = ['总观看次数', '完播次数', '完播率', 
                                   '平均观看时长', '平均视频时长']
        category_stats['完播率'] = (category_stats['完播率'] * 100).round(2)
        category_stats = category_stats.sort_values('完播率', ascending=False)
        
        return category_stats
    
    def analyze_daily_trend(self) -> pd.DataFrame:
        """
        每日趋势分析
        
        Returns:
            DataFrame: 每日统计指标
        """
        if self.valid_data is None:
            raise ValueError("请先过滤数据")
        
        # 确保日期格式正确
        self.valid_data['date'] = pd.to_datetime(self.valid_data['publish_date']).dt.date
        
        daily_stats = self.valid_data.groupby('date').agg({
            'user_id': 'count',  # 播放量
            'user_id': 'nunique',  # 活跃用户数
            'video_id': 'nunique',  # 播放视频数
            'is_completed_num': 'mean'  # 完播率
        }).round(2)
        
        daily_stats.columns = ['播放量', '活跃用户数', '播放视频数', '完播率']
        daily_stats['完播率'] = (daily_stats['完播率'] * 100).round(2)
        
        # 计算日环比
        daily_stats['日环比'] = daily_stats['播放量'].pct_change() * 100
        
        # 计算周标识
        daily_stats['周'] = pd.to_datetime(daily_stats.index).strftime('%Y-W%W')
        
        return daily_stats.round(2)
    
    def analyze_weekly_trend(self) -> pd.DataFrame:
        """
        周趋势分析
        
        Returns:
            DataFrame: 每周统计指标
        """
        daily_stats = self.analyze_daily_trend()
        
        weekly_stats = daily_stats.groupby('周').agg({
            '播放量': 'sum',
            '活跃用户数': 'sum',
            '完播率': 'mean'
        }).round(2)
        
        # 计算周环比
        weekly_stats['周环比'] = weekly_stats['播放量'].pct_change() * 100
        
        return weekly_stats.round(2)
    
    def analyze_duration_completion_correlation(self) -> pd.DataFrame:
        """
        视频时长与完播率相关性分析
        
        Returns:
            DataFrame: 各时长区间统计
        """
        if self.valid_data is None:
            raise ValueError("请先过滤数据")
        
        # 视频时长分箱
        bins = [0, 15, 30, 60, 120, 300, float('inf')]
        labels = ['0-15s', '15-30s', '30-60s', '60s-2min', '2-5min', '5min+']
        
        self.valid_data['duration_bin'] = pd.cut(
            self.valid_data['video_duration'], 
            bins=bins, 
            labels=labels
        )
        
        duration_stats = self.valid_data.groupby('duration_bin').agg({
            'video_id': 'count',  # 观看次数
            'is_completed_num': 'mean',  # 完播率
            'watch_duration': 'mean',  # 平均观看时长
            'video_duration': 'mean'  # 平均视频时长
        }).round(2)
        
        duration_stats.columns = ['观看次数', '完播率', '平均观看时长', '平均视频时长']
        duration_stats['完播率'] = (duration_stats['完播率'] * 100).round(2)
        duration_stats['观看比例'] = (
            duration_stats['平均观看时长'] / duration_stats['平均视频时长'] * 100
        ).round(2)
        
        return duration_stats
    
    def calculate_correlation(self) -> Dict:
        """
        计算相关系数
        
        Returns:
            Dict: 相关系数结果
        """
        if self.valid_data is None:
            raise ValueError("请先过滤数据")
        
        from scipy.stats import pearsonr, spearmanr
        
        # 皮尔逊相关系数（线性相关）
        pearson_corr, pearson_p = pearsonr(
            self.valid_data['video_duration'],
            self.valid_data['is_completed_num']
        )
        
        # 斯皮尔曼相关系数（单调相关）
        spearman_corr, spearman_p = spearmanr(
            self.valid_data['video_duration'],
            self.valid_data['is_completed_num']
        )
        
        return {
            'pearson_correlation': round(pearson_corr, 4),
            'pearson_p_value': round(pearson_p, 4),
            'spearman_correlation': round(spearman_corr, 4),
            'spearman_p_value': round(spearman_p, 4),
            'sample_size': len(self.valid_data)
        }
    
    def export_report(self, output_dir: str = './output'):
        """
        导出分析报告
        
        Args:
            output_dir: 输出目录
        """
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        # 导出各类分析结果
        self.analyze_by_category().to_csv(f'{output_dir}/category_stats.csv')
        self.analyze_daily_trend().to_csv(f'{output_dir}/daily_trend.csv')
        self.analyze_weekly_trend().to_csv(f'{output_dir}/weekly_trend.csv')
        self.analyze_duration_completion_correlation().to_csv(
            f'{output_dir}/duration_completion.csv'
        )
        
        # 导出相关系数
        corr_result = self.calculate_correlation()
        pd.DataFrame([corr_result]).to_csv(
            f'{output_dir}/correlation.csv', index=False
        )
        
        print(f"报告已导出到 {output_dir} 目录")


# 使用示例
if __name__ == '__main__':
    # 创建处理器实例
    processor = VideoDataProcessor('data/watch_logs.csv')
    
    # 加载数据
    processor.load_data()
    
    # 过滤无效观看
    processor.filter_invalid_watch()
    
    # 各类分析
    print("\n=== 类别分析 ===")
    print(processor.analyze_by_category())
    
    print("\n=== 每日趋势 ===")
    print(processor.analyze_daily_trend().head())
    
    print("\n=== 时长与完播率相关性 ===")
    print(processor.analyze_duration_completion_correlation())
    
    print("\n=== 相关系数 ===")
    print(processor.calculate_correlation())
    
    # 导出报告
    processor.export_report()
