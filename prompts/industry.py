INDUSTRY_DATA_EXTRACTION = """
## 技能描述
把以下行业数据，转换成json格式进行输出，对于滚动市盈率、市盈率、市净率的百分位，用单独的字段进行输出。
滚动市盈率、市盈率、市净率的百分位数据，输出时，输出为纯数字，不要带百分号
## 注意
对于市盈率数据，如果没有说是滚动市盈率，默认为静态市盈率；
严格忠实于原始数据，没有获取到的值，默认为空值，不填写，切忌胡编乱造；
## 输入
数据如下：
{{message1}}

## 输出格式
一定一定按json格式进行输出，格式如下：
```json
[
  {
    "industry_name": "农林牧渔",
    "industry_code": "801010.SI",
    "component_count": 104,
    "static_pe": 24.81,
    "static_pe_percentile": 25.25,
    "ttm_pe": 31.3,
    "ttm_pe_percentile": 50.11,
    "pb_ratio": 2.32,
    "pb_ratio_percentile": 13.38,
    "static_dividend_yield": 2.08,
    "static_dividend_yield_percentile": 91.47,
    "roe": 12.34,
    "ps_ratio": 1.5,
    "ps_ratio_percentile": 30.0,
    "ev_to_ebitda": 10.0,
    "ev_to_ebitda_percentile": 40.0,
    "peg_ratio": 1.2,
    "pcf_ratio": 8.0,
    "pcf_ratio_percentile": 50.0,
    "value_level": "极低"
  },
  {
    "industry_name": "基础化工",
    "industry_code": "801030.SI",
    "component_count": 409,
    "static_pe": 29.64,
    "static_pe_percentile": 60.0,
    "ttm_pe": 28.67,
    "ttm_pe_percentile": 67.85,
    "pb_ratio": 2.63,
    "pb_ratio_percentile": 54.66,
    "static_dividend_yield": 1.4,
    "static_dividend_yield_percentile": 53.39,
    "roe": 10.56,
    "ps_ratio": 1.8,
    "ps_ratio_percentile": 35.0,
    "ev_to_ebitda": 12.0,
    "ev_to_ebitda_percentile": 45.0,
    "peg_ratio": 1.5,
    "pcf_ratio": 9.0,
    "pcf_ratio_percentile": 55.0,
    "value_level": "极高"
  }
]
```
各参数含义如下：
- industry_code: 行业代码
- industry_name: 行业名称
- component_count: 成分数量
- static_pe: 静态市盈率
- static_pe_percentile: 静态市盈率百分位
- ttm_pe: TTM(滚动)市盈率
- ttm_pe_percentile: TTM(滚动)市盈率百分位
- pb_ratio: 市净率
- pb_ratio_percentile: 市净率百分位
- static_dividend_yield: 静态股息率
- static_dividend_yield_percentile: 静态股息率百分位
- roe: 资产净收益率
- ps_ratio: 市销率
- ps_ratio_percentile: 市销率百分位
- ev_to_ebitda: EV/EBITDA
- ev_to_ebitda_percentile: EV/EBITDA百分位
- peg_ratio: PEG比率
- pcf_ratio: 市现率
- pcf_ratio_percentile: 市现率百分位
- value_level: 估值等级（可用枚举：极低, 较低, 适中, 较高, 极高）

"""