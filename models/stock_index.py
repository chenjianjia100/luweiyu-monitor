from exts import db
from datetime import datetime


class StockIndex(db.Model):
    __tablename__ = "stock_index"
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    index_code = db.Column(db.String(50), unique=True, nullable=False)
    index_name = db.Column(db.String(100), nullable=False)
    exchange = db.Column(db.String(50))      # 交易所：上证、深证、沪深等
    base_date = db.Column(db.Date)           # 基准日期
    base_point = db.Column(db.Float)         # 基准点数
    publish_date = db.Column(db.Date)        # 发布日期
    remark = db.Column(db.Text)
    index_type = db.Column(db.String(50))       # 指数类型：宽基、行业、主题、策略
    index_scale = db.Column(db.String(50))      # 规模分类：超大盘、大盘、中盘、小微盘、小盘、微盘
    growth_style = db.Column(db.String(50))     # 成长性：价值、均衡、成长、价值成长、成长价值、周期
    comment = db.Column(db.Text)                # 评价
    is_del = db.Column(db.Boolean, default=False)
    create_time = db.Column(db.DateTime, default=datetime.now)
    create_user = db.Column(db.String(100))
    update_time = db.Column(db.DateTime)
    update_user = db.Column(db.String(100))

    daily_metrics = db.relationship('StockIndexDailyMetrics', backref='stock_index', lazy=True)

    def __repr__(self):
        return f"<StockIndex {self.index_code} - {self.index_name}>"

    def to_dict(self):
        return {
            'id': self.id,
            'index_code': self.index_code,
            'index_name': self.index_name,
            'exchange': self.exchange,
            'base_date': self.base_date.strftime('%Y-%m-%d') if self.base_date else None,
            'base_point': self.base_point,
            'publish_date': self.publish_date.strftime('%Y-%m-%d') if self.publish_date else None,
            'remark': self.remark,
            'index_type': self.index_type,
            'index_scale': self.index_scale,
            'growth_style': self.growth_style,
            'comment': self.comment,
            'is_del': self.is_del,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'create_user': self.create_user,
            'update_time': self.update_time.strftime('%Y-%m-%d %H:%M:%S') if self.update_time else None,
            'update_user': self.update_user
        }


class StockIndexDailyMetrics(db.Model):
    __tablename__ = "stock_index_daily_metrics"
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    index_code = db.Column(db.String(50), db.ForeignKey('stock_index.index_code'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    open_point = db.Column(db.Float)         # 开盘点数
    high_point = db.Column(db.Float)         # 最高点数
    low_point = db.Column(db.Float)          # 最低点数
    close_point = db.Column(db.Float)        # 收盘点数
    preclose_point = db.Column(db.Float)     # 昨日收盘点数
    daily_change = db.Column(db.Float)       # 涨跌点数
    daily_change_percent = db.Column(db.Float)  # 涨跌幅(%)
    turnover_rate = db.Column(db.Float)          # 换手率(%)
    pe_static = db.Column(db.Float)              # 静态市盈率
    pe_static_percentile = db.Column(db.Float)   # 静态市盈率百分位(%)
    pe_ttm = db.Column(db.Float)                # 滚动市盈率
    pe_ttm_percentile = db.Column(db.Float)     # 滚动市盈率百分位(%)
    pb_ratio = db.Column(db.Float)              # 市净率
    pb_ratio_percentile = db.Column(db.Float)   # 市净率百分位(%)
    ps_ratio = db.Column(db.Float)              # 市销率
    ps_ratio_percentile = db.Column(db.Float)   # 市销率百分位(%)
    dividend_yield = db.Column(db.Float)             # 股息率(%)
    dividend_yield_percentile = db.Column(db.Float)  # 股息率百分位(%)
    roe = db.Column(db.Float)                        # 净资产收益率(%)
    temperature = db.Column(db.Float)                 # 估值温度(%)
    component_count = db.Column(db.Integer)          # 成分股数量
    total_market_cap = db.Column(db.Float)   # 总市值(亿元)
    free_market_cap = db.Column(db.Float)    # 自由流通市值(亿元)
    volume = db.Column(db.Float)             # 成交量(亿股)
    amount = db.Column(db.Float)             # 成交额(亿元)
    data_source = db.Column(db.String(255))
    value_level = db.Column(db.String(20))
    create_time = db.Column(db.DateTime, default=datetime.now)
    create_user = db.Column(db.String(100))

    __table_args__ = (
        db.UniqueConstraint('index_code', 'date', name='_stock_index_date_unique'),
    )

    def __repr__(self):
        return f"<StockIndexDailyMetrics {self.index_code} - {self.date}>"

    def to_dict(self):
        return {
            'id': self.id,
            'index_code': self.index_code,
            'date': self.date.strftime('%Y-%m-%d') if self.date else None,
            'open_point': self.open_point,
            'high_point': self.high_point,
            'low_point': self.low_point,
            'close_point': self.close_point,
            'preclose_point': self.preclose_point,
            'daily_change': self.daily_change,
            'daily_change_percent': self.daily_change_percent,
            'turnover_rate': self.turnover_rate,
            'pe_static': self.pe_static,
            'pe_static_percentile': self.pe_static_percentile,
            'pe_ttm': self.pe_ttm,
            'pe_ttm_percentile': self.pe_ttm_percentile,
            'pb_ratio': self.pb_ratio,
            'pb_ratio_percentile': self.pb_ratio_percentile,
            'ps_ratio': self.ps_ratio,
            'ps_ratio_percentile': self.ps_ratio_percentile,
            'dividend_yield': self.dividend_yield,
            'dividend_yield_percentile': self.dividend_yield_percentile,
            'roe': self.roe,
            'temperature': self.temperature,
            'component_count': self.component_count,
            'total_market_cap': self.total_market_cap,
            'free_market_cap': self.free_market_cap,
            'volume': self.volume,
            'amount': self.amount,
            'data_source': self.data_source,
            'value_level': self.value_level,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'create_user': self.create_user
        }