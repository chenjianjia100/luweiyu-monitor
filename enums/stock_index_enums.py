from . import BaseEnum


class DataSourceEnum(BaseEnum):
    """
    数据来源枚举
    """
    JIUQUANER = ("0", "韭圈儿")
    LIXINGREN = ("1", "理杏仁")
    BAOSTOCK = ("2", "baostock")
    CUSTOM_UPLOAD = ("3", "手动上传")
    SYSTEM_CALC = ("4", "系统计算")


class TemperatureLevelEnum(BaseEnum):
    """
    温度等级枚举
    """
    COLD = ("0", "寒冷", "#3B82F6")
    COOL = ("1", "偏冷", "#10B981")
    NORMAL = ("2", "正常", "#F59E0B")
    WARM = ("3", "偏热", "#F97316")
    HOT = ("4", "火热", "#EF4444")
    
    def __init__(self, value, label, color):
        super().__init__(value, label)
        self.color = color

class ValueLevelEnum(BaseEnum):
    """
    估值等级枚举
    """
    VERY_LOW = ("0", "极低")
    LOW = ("1", "较低")
    MEDIUM = ("2", "适中")
    HIGH = ("3", "较高")
    VERY_HIGH = ("4", "极高")


class IndexTypeEnum(BaseEnum):
    """
    指数类型枚举
    核心分类：宽基、行业、主题、策略
    """
    WIDE_BASE = ("wide_base", "宽基")
    INDUSTRY = ("industry", "行业")
    THEME = ("theme", "主题")
    STRATEGY = ("strategy", "策略")


class IndexScaleEnum(BaseEnum):
    """
    指数规模类型枚举（市值分级）
    按A股官方标准：超大盘 → 大盘 → 中盘 → 小微盘 → 小盘 → 微盘
    """
    MEGA_CAP = ("mega_cap", "超大盘")
    LARGE_CAP = ("large_cap", "大盘")
    MID_CAP = ("mid_cap", "中盘")
    MICRO_SMALL_CAP = ("micro_small_cap", "小微盘")
    SMALL_CAP = ("small_cap", "小盘")
    MICRO_CAP = ("micro_cap", "微盘")


class IndexGrowthStyleEnum(BaseEnum):
    """
    指数成长性/投资风格枚举
    核心：价值、均衡、成长 | 扩展：价值成长、成长价值、周期、防御
    """
    VALUE = ("value", "价值")
    BALANCE = ("balance", "均衡")
    GROWTH = ("growth", "成长")
    VALUE_GROWTH = ("value_growth", "价值成长")
    GROWTH_VALUE = ("growth_value", "成长价值")
    CYCLE = ("cycle", "周期")
    DEFENSIVE = ("defensive", "防御")