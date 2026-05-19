# 市场温度计 - 股市指数监控程序

基于 Flask 的股市指数估值监控系统，支持指数管理、数据导入、温度计算和可视化展示。

## 功能特性

- 📊 **指数管理**：股市指数基础信息管理（类型、规模、风格等）
- 📈 **日频数据**：支持估值数据的导入和管理
- 🌡️ **温度计算**：多种估值温度计算规则
- 📱 **可视化展示**：温度仪表盘展示
- 🔍 **ETF 查询**：关联 ETF 基金查询
- 🛒 **购物车功能**：临时收藏指数，一键复制

## 技术栈

- Python 3.8+
- Flask 2.x
- SQLite 数据库
- Bootstrap 4
- Font Awesome

## 快速开始

### 环境要求

- Python 3.8 或更高版本
- Git

### 安装步骤

```bash
# 克隆仓库
git clone https://github.com/your-username/luweiyu_monitor.git
cd luweiyu_monitor

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate     # Windows

# 安装依赖
pip install -r requirements.txt

# 启动服务
python app.py
```

### 访问地址

- 默认访问：http://localhost:5000
- 登录账号：admin / 123456

## 项目结构

```
luweiyu_monitor/
├── app.py                 # 应用入口
├── config.py              # 配置文件
├── exts.py                # 扩展初始化
├── requirements.txt       # 依赖列表
├── blueprints/            # 蓝图模块
│   ├── stock_index.py     # 股市指数相关API
│   └── industry.py        # 行业管理API
├── models/                # 数据模型
│   ├── stock_index.py     # 股市指数模型
│   └── industry.py        # 行业模型
├── templates/             # 模板文件
│   ├── stock_index/       # 股市指数页面
│   │   ├── manage.html    # 管理页面
│   │   ├── fetch_data.html # 数据获取页面
│   │   └── thermometer.html # 温度展示页面
│   └── industry/          # 行业管理页面
├── static/                # 静态资源
├── data/                  # 数据库文件（不上传）
└── orm_utils/             # 数据库工具脚本
```

## 核心功能说明

### 估值温度计算规则

| 规则 | 计算公式 | 适用场景 |
|------|----------|----------|
| 规则1 | PE-TTM×0.3 + PB×0.7 | 行业指数 |
| 规则2 | PE-TTM×0.5 + PB×0.5 | 宽基/主题/策略指数 |
| 规则3 | 自动选择 | 根据指数类型自动选择规则 |

### 指数分类

- **类型**：宽基、行业、主题、策略
- **规模**：超大盘、大盘、中盘、小微盘、小盘、微盘
- **风格**：价值、均衡、成长、价值成长、成长价值、周期

## 数据库结构

### stock_index 表（基础信息）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| index_code | String | 指数代码 |
| index_name | String | 指数名称 |
| index_type | String | 指数类型 |
| index_scale | String | 规模分类 |
| growth_style | String | 成长性 |
| comment | Text | 评价 |

### stock_index_daily_metrics 表（日频数据）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| index_code | String | 指数代码 |
| date | Date | 数据日期 |
| pe_ttm | Float | 滚动市盈率 |
| pe_ttm_percentile | Float | 滚动市盈率百分位 |
| pb_ratio | Float | 市净率 |
| pb_ratio_percentile | Float | 市净率百分位 |
| temperature | Float | 估值温度 |

## 开发说明

### 添加新功能

1. 在 `models/` 目录创建数据模型
2. 在 `blueprints/` 目录创建 API 路由
3. 在 `templates/` 目录创建页面模板

### 数据库迁移

数据库文件位于 `data/monitor_data.db`，该目录已在 `.gitignore` 中排除。

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！
