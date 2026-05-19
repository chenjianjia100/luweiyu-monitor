from exts import db
from datetime import datetime


class Etf(db.Model):
    __tablename__ = 'etf'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    etf_code = db.Column(db.String(50), nullable=False, unique=True)
    etf_name = db.Column(db.String(100), nullable=False)
    tracking_index_code = db.Column(db.String(50))
    level_1_industry = db.Column(db.String(100))
    level_2_industry = db.Column(db.String(100))
    fund_company = db.Column(db.String(200))
    establish_date = db.Column(db.Date)
    management_fee = db.Column(db.Float)
    custody_fee = db.Column(db.Float)
    remark = db.Column(db.Text)
    is_del = db.Column(db.Boolean, default=False)
    create_time = db.Column(db.DateTime, default=datetime.now)
    create_user = db.Column(db.String(100))
    update_time = db.Column(db.DateTime, onupdate=datetime.now)
    update_user = db.Column(db.String(100))

    daily_metrics = db.relationship('EtfDailyMetrics', backref='etf', lazy='dynamic')

    def to_dict(self):
        return {
            'id': self.id,
            'etf_code': self.etf_code,
            'etf_name': self.etf_name,
            'tracking_index_code': self.tracking_index_code,
            'level_1_industry': self.level_1_industry,
            'level_2_industry': self.level_2_industry,
            'fund_company': self.fund_company,
            'establish_date': self.establish_date.strftime('%Y-%m-%d') if self.establish_date else None,
            'management_fee': self.management_fee,
            'custody_fee': self.custody_fee,
            'remark': self.remark,
            'is_del': self.is_del,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'create_user': self.create_user,
            'update_time': self.update_time.strftime('%Y-%m-%d %H:%M:%S') if self.update_time else None,
            'update_user': self.update_user
        }


class EtfDailyMetrics(db.Model):
    __tablename__ = 'etf_daily_metrics'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    etf_id = db.Column(db.Integer, db.ForeignKey('etf.id'), nullable=False)
    trade_date = db.Column(db.Date, nullable=False)
    open_price = db.Column(db.Float)
    high_price = db.Column(db.Float)
    low_price = db.Column(db.Float)
    close_price = db.Column(db.Float)
    preclose_price = db.Column(db.Float)
    volume = db.Column(db.Float)
    trading_volume = db.Column(db.Float)
    turnover_rate = db.Column(db.Float)
    fund_scale = db.Column(db.Float)
    iopv = db.Column(db.Float)
    premium_discount_percent = db.Column(db.Float)
    ttm_pe = db.Column(db.Float)
    pb_ratio = db.Column(db.Float)
    pe_percentile_5y = db.Column(db.Float)
    dividend_yield = db.Column(db.Float)
    avg_volume_20d = db.Column(db.Float)
    return_1m = db.Column(db.Float)
    return_3m = db.Column(db.Float)
    return_1y = db.Column(db.Float)
    max_drawdown_1y = db.Column(db.Float)
    update_time = db.Column(db.DateTime, default=datetime.now)
    is_del = db.Column(db.Boolean, default=False)
    create_time = db.Column(db.DateTime, default=datetime.now)
    create_user = db.Column(db.String(100))
    # Baostock新增字段
    adjustflag = db.Column(db.Integer)      # 复权状态: 1=后复权 2=前复权 3=不复权
    tradestatus = db.Column(db.Integer)     # 交易状态: 1=正常交易 0=停牌
    ps_ttm = db.Column(db.Float)            # 滚动市销率
    pcf_ncf_ttm = db.Column(db.Float)       # 滚动市现率
    is_st = db.Column(db.Integer)           # 是否ST股: 1=是ST 0=不是ST

    __table_args__ = (
        db.UniqueConstraint('etf_id', 'trade_date', name='u_etf_trade_date'),
    )

    def to_dict(self):
        return {
            'id': self.id,
            'etf_id': self.etf_id,
            'etf_code': self.etf.etf_code if self.etf else None,
            'etf_name': self.etf.etf_name if self.etf else None,
            'trade_date': self.trade_date.strftime('%Y-%m-%d') if self.trade_date else None,
            'open_price': self.open_price,
            'high_price': self.high_price,
            'low_price': self.low_price,
            'close_price': self.close_price,
            'preclose_price': self.preclose_price,
            'volume': self.volume,
            'daily_change_percent': self.daily_change_percent,
            'trading_volume': self.trading_volume,
            'turnover_rate': self.turnover_rate,
            'fund_scale': self.fund_scale,
            'iopv': self.iopv,
            'premium_discount_percent': self.premium_discount_percent,
            'ttm_pe': self.ttm_pe,
            'pb_ratio': self.pb_ratio,
            'pe_percentile_5y': self.pe_percentile_5y,
            'dividend_yield': self.dividend_yield,
            'avg_volume_20d': self.avg_volume_20d,
            'return_1m': self.return_1m,
            'return_3m': self.return_3m,
            'return_1y': self.return_1y,
            'max_drawdown_1y': self.max_drawdown_1y,
            'update_time': self.update_time.strftime('%Y-%m-%d %H:%M:%S') if self.update_time else None,
            'is_del': self.is_del,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'create_user': self.create_user,
            # Baostock新增字段
            'adjustflag': self.adjustflag,
            'tradestatus': self.tradestatus,
            'ps_ttm': self.ps_ttm,
            'pcf_ncf_ttm': self.pcf_ncf_ttm,
            'is_st': self.is_st
        }
