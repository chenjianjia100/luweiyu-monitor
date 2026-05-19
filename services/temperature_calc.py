# -*- coding: utf-8 -*-
"""
行业温度计算工具
独立的温度计算模块，避免依赖pandas等重型库
"""


def calculate_industry_temperature(ttm_pe_percentile, pb_ratio_percentile, w1=0.3, w2=0.7):
    """
    计算行业温度

    参数:
        ttm_pe_percentile: 滚动市盈率(TTM)百分位，范围0-100
        pb_ratio_percentile: 市净率百分位，范围0-100
        w1: 滚动市盈率百分位权重，默认0.3
        w2: 市净率百分位权重，默认0.7

    返回:
        float: 行业温度值，范围0-100

    说明:
        温度 = w1 * 滚动市盈率百分位 + w2 * 市净率百分位
        温度越高表示估值越高（越热），温度越低表示估值越低（越冷）
    """
    if ttm_pe_percentile is None or pb_ratio_percentile is None:
        return None

    try:
        ttm_pe_percentile = float(ttm_pe_percentile)
        pb_ratio_percentile = float(pb_ratio_percentile)

        temperature = w1 * ttm_pe_percentile + w2 * pb_ratio_percentile

        return round(temperature, 2)
    except (ValueError, TypeError):
        return None


def calculate_stock_index_temperature(pe_ttm_percentile, pb_ratio_percentile, w1=0.3, w2=0.7):
    """
    计算股市指数温度

    参数:
        pe_ttm_percentile: 滚动市盈率(TTM)百分位，范围0-100
        pb_ratio_percentile: 市净率百分位，范围0-100
        w1: 滚动市盈率百分位权重，默认0.3
        w2: 市净率百分位权重，默认0.7

    返回:
        float: 指数温度值，范围0-100

    说明:
        温度 = w1 * 滚动市盈率百分位 + w2 * 市净率百分位
        温度越高表示估值越高（越热），温度越低表示估值越低（越冷）
    """
    if pe_ttm_percentile is None or pb_ratio_percentile is None:
        return None

    try:
        pe_ttm_percentile = float(pe_ttm_percentile)
        pb_ratio_percentile = float(pb_ratio_percentile)

        temperature = w1 * pe_ttm_percentile + w2 * pb_ratio_percentile

        return round(temperature, 2)
    except (ValueError, TypeError):
        return None