from enum import Enum


class BaseEnum(Enum):
    """
    基础枚举类，提供通用方法供下拉选择框使用
    
    使用示例：
    class DataSourceEnum(BaseEnum):
        DOUBAN = ("douban", "豆瓣")
        DOUBAO = ("doubao", "豆包")
    
    # 获取所有选项 (适合下拉框)
    DataSourceEnum.to_options()  
    # 返回: [{'value': 'douban', 'label': '豆瓣'}, {'value': 'doubao', 'label': '豆包'}]
    
    # 从值获取标签
    DataSourceEnum.get_label('douban')  
    # 返回: '豆瓣'
    
    # 检查值是否有效
    DataSourceEnum.is_valid('douban')  
    # 返回: True
    """
    
    def __init__(self, value, label):
        self._value_ = value
        self.label = label
    
    @classmethod
    def to_options(cls):
        """
        转换为下拉选择框选项格式
        返回: [{'value': 'xxx', 'label': 'xxx'}, ...]
        """
        return [{'value': item.value, 'label': item.label} for item in cls]
    
    @classmethod
    def get_label(cls, value, default=None):
        """
        根据值获取对应的标签
        """
        for item in cls:
            if item.value == value:
                return item.label
        return default
    
    @classmethod
    def is_valid(cls, value):
        """
        检查值是否在枚举中
        """
        return any(item.value == value for item in cls)
    
    @classmethod
    def get_values(cls):
        """
        获取所有枚举值
        """
        return [item.value for item in cls]
    
    @classmethod
    def get_labels(cls):
        """
        获取所有标签
        """
        return [item.label for item in cls]
    
    @classmethod
    def get_value_by_label(cls, label, default=None):
        """
        根据标签获取对应的枚举值
        """
        for item in cls:
            if item.label == label:
                return item.value
        return default
