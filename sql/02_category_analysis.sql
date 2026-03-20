-- ============================================
-- 短视频平台数据分析 - 类别分析模块
-- 功能：按类别聚合，计算各类别视频的平均完播率
-- ============================================

-- 基础类别统计
SELECT 
    category AS 视频类别,
    COUNT(*) AS 总观看次数,
    SUM(CASE WHEN is_completed = '是' THEN 1 ELSE 0 END) AS 完播次数,
    SUM(CASE WHEN is_completed = '否' THEN 1 ELSE 0 END) AS 未完播次数,
    ROUND(
        AVG(CASE WHEN is_completed = '是' THEN 1.0 ELSE 0.0 END) * 100, 
        2
    ) AS 平均完播率_百分比,
    ROUND(AVG(watch_duration), 2) AS 平均观看时长_秒,
    ROUND(AVG(video_duration), 2) AS 平均视频时长_秒
FROM valid_watch_logs
GROUP BY category
ORDER BY 平均完播率_百分比 DESC;

-- 类别完播率详细分析（包含标准差）
SELECT 
    category AS 视频类别,
    COUNT(*) AS 样本量,
    ROUND(
        AVG(CASE WHEN is_completed = '是' THEN 1.0 ELSE 0.0 END) * 100, 
        2
    ) AS 平均完播率,
    ROUND(
        STDDEV(CASE WHEN is_completed = '是' THEN 1.0 ELSE 0.0 END) * 100,
        2
    ) AS 完播率标准差,
    ROUND(MIN(CASE WHEN is_completed = '是' THEN 1.0 ELSE 0.0 END) * 100, 2) AS 最小完播率,
    ROUND(MAX(CASE WHEN is_completed = '是' THEN 1.0 ELSE 0.0 END) * 100, 2) AS 最大完播率
FROM valid_watch_logs
GROUP BY category
ORDER BY 平均完播率 DESC;

-- 类别趋势分析（按月）
SELECT 
    DATE_FORMAT(publish_date, '%Y-%m') AS 月份,
    category AS 视频类别,
    COUNT(*) AS 观看次数,
    ROUND(
        AVG(CASE WHEN is_completed = '是' THEN 1.0 ELSE 0.0 END) * 100, 
        2
    ) AS 完播率
FROM valid_watch_logs
GROUP BY DATE_FORMAT(publish_date, '%Y-%m'), category
ORDER BY 月份 DESC, 完播率 DESC;
