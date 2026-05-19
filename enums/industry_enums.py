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

class IndustrySortEnum(BaseEnum):
    """
    行业排序字段枚举
    """
    INDUSTRY_CODE = ("0", "行业代码")
    TEMPERATURE = ("1", "温度")
    PE = ("2", "市盈率")
    PB = ("3", "市净率")
    ROE = ("4", "ROE")


class SortOrderEnum(BaseEnum):
    """
    排序顺序枚举
    """
    ASC = ("0", "正序")
    DESC = ("1", "倒序")


class IndicatorTypeEnum(BaseEnum):
    """
    指标类型枚举
    """
    STATIC_PE = ("0", "静态市盈率")
    TTM_PE = ("1", "滚动市盈率(TTM)")
    PB_RATIO = ("2", "市净率")
    DIVIDEND_YIELD = ("3", "股息率")
    ROE = ("4", "净资产收益率")
    TEMPERATURE = ("5", "温度")


class YesNoEnum(BaseEnum):
    """
    是/否枚举
    """
    YES = ("1", "是")
    NO = ("0", "否")


class IndustryStatusEnum(BaseEnum):
    """
    行业状态枚举
    """
    ACTIVE = ("0", "正常")
    DELETED = ("1", "已删除")
