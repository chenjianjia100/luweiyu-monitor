from exts import db
from datetime import datetime

class IndustryModel(db.Model):
    __tablename__ = "industry"
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    industry_code = db.Column(db.String(50), unique=True, nullable=False)
    industry_name = db.Column(db.String(100), nullable=False)
    is_del = db.Column(db.Boolean, default=False)
    create_time = db.Column(db.DateTime, default=datetime.now)
    create_user = db.Column(db.String(100))
    update_time = db.Column(db.DateTime)
    update_user = db.Column(db.String(100))

    daily_metrics = db.relationship('IndustryDailyMetrics', backref='industry', lazy=True)

    def __repr__(self):
        return f"<IndustryModel {self.industry_code} - {self.industry_name}>"

    def to_dict(self):
        return {
            'id': self.id,
            'industry_code': self.industry_code,
            'industry_name': self.industry_name,
            'is_del': self.is_del,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'create_user': self.create_user,
            'update_time': self.update_time.strftime('%Y-%m-%d %H:%M:%S') if self.update_time else None,
            'update_user': self.update_user
        }


class IndustryDailyMetrics(db.Model):
    __tablename__ = "industry_daily_metrics"
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    industry_code = db.Column(db.String(50), db.ForeignKey('industry.industry_code'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    component_count = db.Column(db.Integer, default=0)
    static_pe = db.Column(db.Float)
    static_pe_percentile = db.Column(db.Float)
    ttm_pe = db.Column(db.Float)
    ttm_pe_percentile = db.Column(db.Float)
    pb_ratio = db.Column(db.Float)
    pb_ratio_percentile = db.Column(db.Float)
    static_dividend_yield = db.Column(db.Float)
    static_dividend_yield_percentile = db.Column(db.Float)
    temperature = db.Column(db.Float)
    roe = db.Column(db.Float)
    data_source = db.Column(db.String(255))
    ps_ratio = db.Column(db.Float)
    ps_ratio_percentile = db.Column(db.Float)
    ev_to_ebitda = db.Column(db.Float)
    ev_to_ebitda_percentile = db.Column(db.Float)
    peg_ratio = db.Column(db.Float)
    pcf_ratio = db.Column(db.Float)
    pcf_ratio_percentile = db.Column(db.Float)
    value_level = db.Column(db.String(20))
    create_time = db.Column(db.DateTime, default=datetime.now)
    create_user = db.Column(db.String(100))

    __table_args__ = (
        db.UniqueConstraint('industry_code', 'date', name='_industry_date_unique'),
    )

    def __repr__(self):
        return f"<IndustryDailyMetrics {self.industry_code} - {self.date}>"

    def to_dict(self):
        return {
            'id': self.id,
            'industry_code': self.industry_code,
            'date': self.date.strftime('%Y-%m-%d') if self.date else None,
            'component_count': self.component_count,
            'static_pe': self.static_pe,
            'static_pe_percentile': self.static_pe_percentile,
            'ttm_pe': self.ttm_pe,
            'ttm_pe_percentile': self.ttm_pe_percentile,
            'pb_ratio': self.pb_ratio,
            'pb_ratio_percentile': self.pb_ratio_percentile,
            'static_dividend_yield': self.static_dividend_yield,
            'static_dividend_yield_percentile': self.static_dividend_yield_percentile,
            'temperature': self.temperature,
            'roe': self.roe,
            'data_source': self.data_source,
            'ps_ratio': self.ps_ratio,
            'ps_ratio_percentile': self.ps_ratio_percentile,
            'ev_to_ebitda': self.ev_to_ebitda,
            'ev_to_ebitda_percentile': self.ev_to_ebitda_percentile,
            'peg_ratio': self.peg_ratio,
            'pcf_ratio': self.pcf_ratio,
            'pcf_ratio_percentile': self.pcf_ratio_percentile,
            'value_level': self.value_level,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'create_user': self.create_user
        }