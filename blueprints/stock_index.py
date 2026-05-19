from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify, Response
import sqlite3
import config
from functools import wraps
from datetime import datetime
import csv
import io
import json
from services.temperature_calc import calculate_stock_index_temperature
from services.llm_service import fetch_and_parse_stock_index_data
from agents.stock_index_data_extraction import stream as extraction_stream
from enums.stock_index_enums import DataSourceEnum, IndexTypeEnum, IndexScaleEnum, IndexGrowthStyleEnum

bp = Blueprint('stock_index', __name__, url_prefix='/stock_index')


def get_db_connection():
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login_page'))
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM user WHERE id = ?", (session['user_id'],))
        user = cursor.fetchone()
        conn.close()
        if not user or not user['is_staff']:
            flash("无权限访问")
            return redirect(url_for('assistant.toolbox_page'))
        return f(*args, **kwargs)
    return decorated_function


@bp.route("/manage")
@login_required
def manage_stock_index():
    latest = request.args.get('latest', '0') == '1'
    sort_by = request.args.get('sort_by', 'index_code')
    sort_order = request.args.get('sort_order', 'asc')

    conn = get_db_connection()
    cursor = conn.cursor()

    if latest:
        cursor.execute("SELECT MAX(date) as latest_date FROM stock_index_daily_metrics")
        result = cursor.fetchone()
        filter_date = result['latest_date'] if result and result['latest_date'] else datetime.now().strftime('%Y-%m-%d')
    else:
        filter_date = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))

    order_by = "i.index_code" if sort_by == 'index_code' else "d.temperature"
    order_dir = "ASC" if sort_order == 'asc' else "DESC"

    cursor.execute(f"""
        SELECT i.id, i.index_code, i.index_name, i.exchange, i.index_type, i.index_scale, i.growth_style, i.comment, i.is_del,
               d.pe_ttm, d.pe_ttm_percentile, d.pb_ratio, d.pb_ratio_percentile,
               d.pe_static, d.pe_static_percentile, d.ps_ratio, d.ps_ratio_percentile,
               d.dividend_yield, d.dividend_yield_percentile, d.temperature, 
               d.roe, d.value_level, d.data_source, d.date
        FROM stock_index i
        LEFT JOIN stock_index_daily_metrics d ON i.index_code = d.index_code AND d.date = ?
        WHERE i.is_del = 0
        ORDER BY {order_by} {order_dir}
    """, (filter_date,))

    indexes = cursor.fetchall()
    conn.close()

    index_list = []
    for row in indexes:
        index_list.append({
            'id': row['id'],
            'index_code': row['index_code'],
            'index_name': row['index_name'],
            'exchange': row['exchange'] if row['exchange'] else '-',
            'index_type': IndexTypeEnum.get_label(row['index_type'], '-') if row['index_type'] else '-',
            'index_scale': IndexScaleEnum.get_label(row['index_scale'], '-') if row['index_scale'] else '-',
            'growth_style': IndexGrowthStyleEnum.get_label(row['growth_style'], '-') if row['growth_style'] else '-',
            'comment': row['comment'] if row['comment'] else '-',
            'pe_ttm': round(row['pe_ttm'], 2) if row['pe_ttm'] else '-',
            'pe_ttm_percentile': round(row['pe_ttm_percentile'], 2) if row['pe_ttm_percentile'] else '-',
            'pb_ratio': round(row['pb_ratio'], 2) if row['pb_ratio'] else '-',
            'pb_ratio_percentile': round(row['pb_ratio_percentile'], 2) if row['pb_ratio_percentile'] else '-',
            'pe_static': round(row['pe_static'], 2) if row['pe_static'] else '-',
            'pe_static_percentile': round(row['pe_static_percentile'], 2) if row['pe_static_percentile'] else '-',
            'ps_ratio': round(row['ps_ratio'], 2) if row['ps_ratio'] else '-',
            'ps_ratio_percentile': round(row['ps_ratio_percentile'], 2) if row['ps_ratio_percentile'] else '-',
            'dividend_yield': round(row['dividend_yield'], 2) if row['dividend_yield'] else '-',
            'dividend_yield_percentile': round(row['dividend_yield_percentile'], 2) if row['dividend_yield_percentile'] else '-',
            'temperature': round(row['temperature'], 2) if row['temperature'] else '-',
            'roe': round(row['roe'], 2) if row['roe'] else '-',
            'value_level': row['value_level'] if row['value_level'] else '-',
            'data_source': DataSourceEnum.get_label(row['data_source'], '-') if row['data_source'] else '-',
            'metrics_date': row['date'] if row['date'] else '-'
        })

    return render_template("stock_index/manage.html", indexes=index_list, filter_date=filter_date,
                          sort_by=sort_by, sort_order=sort_order)


@bp.route("/thermometer")
def thermometer():
    latest = request.args.get('latest', '0') == '1'
    filter_name = request.args.get('name', '').strip()

    conn = get_db_connection()
    cursor = conn.cursor()

    if latest:
        cursor.execute("SELECT MAX(date) as latest_date FROM stock_index_daily_metrics")
        result = cursor.fetchone()
        filter_date = result['latest_date'] if result and result['latest_date'] else datetime.now().strftime('%Y-%m-%d')
    else:
        filter_date = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
        cursor.execute("SELECT MAX(date) as latest_date FROM stock_index_daily_metrics WHERE date <= ?", (filter_date,))
        result = cursor.fetchone()
        if result and result['latest_date']:
            filter_date = result['latest_date']

    if filter_name:
        cursor.execute("""
            SELECT i.index_code, i.index_name, i.exchange,
                   d.pe_ttm, d.pe_ttm_percentile, d.pb_ratio, d.pb_ratio_percentile,
                   d.dividend_yield, d.dividend_yield_percentile, d.temperature, d.date,
                   d.pe_static, d.pe_static_percentile, d.ps_ratio, d.ps_ratio_percentile,
                   d.value_level
            FROM stock_index i
            LEFT JOIN stock_index_daily_metrics d ON i.index_code = d.index_code AND d.date = ?
            WHERE i.is_del = 0 AND (i.index_name LIKE ? OR i.index_code LIKE ?)
            ORDER BY d.temperature ASC NULLS LAST
        """, (filter_date, f'%{filter_name}%', f'%{filter_name}%'))
    else:
        cursor.execute("""
            SELECT i.index_code, i.index_name, i.exchange,
                   d.pe_ttm, d.pe_ttm_percentile, d.pb_ratio, d.pb_ratio_percentile,
                   d.dividend_yield, d.dividend_yield_percentile, d.temperature, d.date,
                   d.pe_static, d.pe_static_percentile, d.ps_ratio, d.ps_ratio_percentile,
                   d.value_level
            FROM stock_index i
            LEFT JOIN stock_index_daily_metrics d ON i.index_code = d.index_code AND d.date = ?
            WHERE i.is_del = 0
            ORDER BY d.temperature ASC NULLS LAST
        """, (filter_date,))

    indexes = cursor.fetchall()
    conn.close()

    index_list = []
    for row in indexes:
        temp = row['temperature']
        
        if temp is None:
            temp_class = ''
            temp_display = '--'
        else:
            temp_class = 'temp-cold' if temp <= 30 else ('temp-cool' if temp <= 50 else ('temp-warm' if temp <= 70 else 'temp-hot'))
            temp_display = round(temp, 0)

        value_level = row['value_level']
        value_level_class = ''
        if value_level:
            value_level_lower = value_level.lower()
            if '极低' in value_level_lower or 'very_low' in value_level_lower:
                value_level_class = 'value-very-low'
            elif '低' in value_level_lower or 'low' in value_level_lower:
                value_level_class = 'value-low'
            elif '中' in value_level_lower or 'medium' in value_level_lower:
                value_level_class = 'value-medium'
            elif '高' in value_level_lower and '极' not in value_level_lower or 'high' in value_level_lower and 'very' not in value_level_lower:
                value_level_class = 'value-high'
            elif '极高' in value_level_lower or 'very_high' in value_level_lower:
                value_level_class = 'value-very-high'

        index_list.append({
            'index_code': row['index_code'],
            'index_name': row['index_name'],
            'exchange': row['exchange'] if row['exchange'] else '-',
            'temperature': temp_display,
            'temp_class': temp_class,
            'temp_trend': 'up' if temp and temp > 50 else 'down' if temp and temp < 30 else 'neutral',
            'pe_ttm': round(row['pe_ttm'], 2) if row['pe_ttm'] else '-',
            'pe_ttm_percentile': round(row['pe_ttm_percentile'], 2) if row['pe_ttm_percentile'] else '-',
            'pb': round(row['pb_ratio'], 2) if row['pb_ratio'] else '-',
            'pb_ratio_percentile': round(row['pb_ratio_percentile'], 2) if row['pb_ratio_percentile'] else '-',
            'dividend_yield': round(row['dividend_yield'], 2) if row['dividend_yield'] else '-',
            'dividend_yield_percentile': round(row['dividend_yield_percentile'], 2) if row['dividend_yield_percentile'] else '-',
            'pe_static': round(row['pe_static'], 2) if row['pe_static'] else '-',
            'pe_static_percentile': round(row['pe_static_percentile'], 2) if row['pe_static_percentile'] else '-',
            'ps_ratio': round(row['ps_ratio'], 2) if row['ps_ratio'] else '-',
            'ps_ratio_percentile': round(row['ps_ratio_percentile'], 2) if row['ps_ratio_percentile'] else '-',
            'value_level': value_level if value_level else '-',
            'value_level_class': value_level_class
        })

    return render_template("stock_index/thermometer.html", indexes=index_list, filter_date=filter_date, filter_name=filter_name)


@bp.route("/calculate_temperature", methods=['POST'])
@login_required
def calculate_temperature():
    data_date = request.form.get('date')
    rule = request.form.get('rule', 'rule1')
    
    if not data_date:
        flash("请选择数据日期")
        return redirect(url_for('stock_index.manage_stock_index'))
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        query = """
            SELECT m.id, m.index_code, m.pe_ttm_percentile, m.pe_static_percentile, m.pb_ratio_percentile, m.ps_ratio_percentile,
                   s.index_type
            FROM stock_index_daily_metrics m
            LEFT JOIN stock_index s ON m.index_code = s.index_code
            WHERE m.date = ?
        """
        params = [data_date]
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        if not rows:
            flash("未找到符合条件的数据，请检查日期设置")
            conn.close()
            return redirect(url_for('stock_index.manage_stock_index'))
        
        count = 0
        skipped_count = 0
        for row in rows:
            id_val = row['id']
            index_code = row['index_code']
            index_type = row['index_type']
            pe_ttm_pct = row['pe_ttm_percentile']
            pe_static_pct = row['pe_static_percentile']
            pb_pct = row['pb_ratio_percentile']
            ps_pct = row['ps_ratio_percentile']
            
            if pb_pct is None or pb_pct == '':
                skipped_count += 1
                continue
            
            current_rule = rule
            if rule == 'rule3':
                if index_type == 'industry':
                    current_rule = 'rule1'
                else:
                    current_rule = 'rule2'
                
            if current_rule == 'rule1':
                if pe_ttm_pct is not None and pe_ttm_pct != '':
                    temperature = pe_ttm_pct * 0.3 + pb_pct * 0.7
                else:
                    temperature = pb_pct * 0.7
            else:
                if pe_ttm_pct is not None and pe_ttm_pct != '':
                    temperature = pe_ttm_pct * 0.5 + pb_pct * 0.5
                else:
                    temperature = pb_pct * 0.5
            
            temperature = round(temperature, 2)
            
            cursor.execute("""
                UPDATE stock_index_daily_metrics
                SET temperature = ?
                WHERE id = ?
            """, (temperature, id_val))
            count += 1
        
        conn.commit()
        if skipped_count > 0:
            flash(f"成功计算 {count} 条数据的温度，跳过 {skipped_count} 条缺少PB百分位的数据")
        else:
            flash(f"成功计算 {count} 条数据的温度")
        
    except Exception as e:
        conn.rollback()
        flash(f"计算失败：{str(e)}")
    finally:
        conn.close()
    
    return redirect(url_for('stock_index.manage_stock_index'))


@bp.route("/fetch")
@login_required
def fetch_page():
    current_date = datetime.now().strftime('%Y-%m-%d')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM llm")
    llms = cursor.fetchall()
    conn.close()
    
    return render_template("stock_index/fetch_data.html", current_date=current_date, llms=llms)


@bp.route("/extract", methods=['POST'])
@login_required
def extract_data():
    input_text = request.form.get('input_text', '')
    llm_name = request.form.get('llm_name', '')
    llm_base_url = request.form.get('llm_base_url', '')
    llm_api_key = request.form.get('llm_api_key', '')
    llm_request_type = request.form.get('llm_request_type', 'openai')
    llm_max_tokens = int(request.form.get('llm_max_tokens', 5000))
    
    print(f"[DEBUG] extract_data called with:")
    print(f"  input_text: {input_text[:50]}..." if len(input_text) > 50 else f"  input_text: {input_text}")
    print(f"  llm_name: {llm_name}")
    print(f"  llm_base_url: {llm_base_url}")
    print(f"  llm_request_type: {llm_request_type}")
    print(f"  llm_max_tokens: {llm_max_tokens}")
    
    return Response(
        extraction_stream(input_text, model_name=llm_name, api_key=llm_api_key, 
                         base_url=llm_base_url, request_type=llm_request_type, 
                         max_tokens=llm_max_tokens),
        mimetype='text/plain'
    )


@bp.route("/fetch_from_doubao")
@login_required
def fetch_from_doubao():
    try:
        raw_data, data = fetch_and_parse_stock_index_data()
        return jsonify({
            'success': True,
            'data': data,
            'raw': raw_data,
            'message': '拉取成功'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'data': [],
            'raw': '',
            'message': str(e)
        })


@bp.route("/save_fetched_data", methods=['POST'])
@login_required
def save_fetched_data():
    try:
        req_data = request.get_json()
        index_data = req_data.get('data', [])
        data_date = req_data.get('date', datetime.now().strftime('%Y-%m-%d'))

        conn = get_db_connection()
        cursor = conn.cursor()

        index_added = 0
        index_updated = 0
        metrics_added = 0
        metrics_updated = 0

        for item in index_data:
            index_code = item.get('index_code', '').strip()
            index_name = item.get('index_name', '').strip()

            def safe_float(value):
                if value is None or value == '':
                    return None
                try:
                    return float(value)
                except (ValueError, TypeError):
                    return None

            if not index_code or not index_name:
                continue

            cursor.execute("SELECT * FROM stock_index WHERE index_code = ?", (index_code,))
            existing = cursor.fetchone()

            if existing:
                cursor.execute("""
                    UPDATE stock_index SET index_name = ?, exchange = ?, update_time = CURRENT_TIMESTAMP
                    WHERE index_code = ?
                """, (index_name, item.get('exchange'), index_code))
                index_updated += 1
            else:
                cursor.execute("""
                    INSERT INTO stock_index (index_code, index_name, exchange)
                    VALUES (?, ?, ?)
                """, (index_code, index_name, item.get('exchange')))
                index_added += 1

            pe_ttm = safe_float(item.get('pe_ttm'))
            pe_ttm_percentile = safe_float(item.get('pe_ttm_percentile'))
            pb_ratio = safe_float(item.get('pb_ratio'))
            pb_ratio_percentile = safe_float(item.get('pb_ratio_percentile'))
            pe_static = safe_float(item.get('pe_static'))
            pe_static_percentile = safe_float(item.get('pe_static_percentile'))
            ps_ratio = safe_float(item.get('ps_ratio'))
            ps_ratio_percentile = safe_float(item.get('ps_ratio_percentile'))
            dividend_yield = safe_float(item.get('dividend_yield'))
            dividend_yield_percentile = safe_float(item.get('dividend_yield_percentile'))
            roe = safe_float(item.get('roe'))
            data_source = item.get('data_source') or '4'

            temperature = calculate_stock_index_temperature(pe_ttm_percentile, pb_ratio_percentile)

            cursor.execute("SELECT * FROM stock_index_daily_metrics WHERE index_code = ? AND date = ?", (index_code, data_date))
            existing_metrics = cursor.fetchone()

            if existing_metrics:
                cursor.execute("""
                    UPDATE stock_index_daily_metrics
                    SET pe_ttm = ?, pe_ttm_percentile = ?, pb_ratio = ?, pb_ratio_percentile = ?,
                        pe_static = ?, pe_static_percentile = ?, ps_ratio = ?, ps_ratio_percentile = ?,
                        dividend_yield = ?, dividend_yield_percentile = ?, temperature = ?,
                        roe = ?, data_source = ?
                    WHERE index_code = ? AND date = ?
                """, (pe_ttm, pe_ttm_percentile, pb_ratio, pb_ratio_percentile,
                      pe_static, pe_static_percentile, ps_ratio, ps_ratio_percentile,
                      dividend_yield, dividend_yield_percentile, temperature,
                      roe, data_source, index_code, data_date))
                metrics_updated += 1
            else:
                cursor.execute("""
                    INSERT INTO stock_index_daily_metrics
                    (index_code, date, pe_ttm, pe_ttm_percentile, pb_ratio, pb_ratio_percentile,
                     pe_static, pe_static_percentile, ps_ratio, ps_ratio_percentile,
                     dividend_yield, dividend_yield_percentile, temperature, roe, data_source)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (index_code, data_date, pe_ttm, pe_ttm_percentile, pb_ratio, pb_ratio_percentile,
                      pe_static, pe_static_percentile, ps_ratio, ps_ratio_percentile,
                      dividend_yield, dividend_yield_percentile, temperature, roe, data_source))
                metrics_added += 1

        conn.commit()
        conn.close()

        return jsonify({
            'success': True,
            'index_added': index_added,
            'index_updated': index_updated,
            'metrics_added': metrics_added,
            'metrics_updated': metrics_updated,
            'message': '保存成功'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        })


@bp.route("/add", methods=['POST'])
@login_required
def add_stock_index():
    index_code = request.form.get('index_code', '').strip()
    index_name = request.form.get('index_name', '').strip()
    exchange = request.form.get('exchange', '').strip()
    index_type = request.form.get('index_type', '').strip()
    index_scale = request.form.get('index_scale', '').strip()
    growth_style = request.form.get('growth_style', '').strip()
    comment = request.form.get('comment', '').strip()

    if not index_code or not index_name:
        flash("指数代码和指数名称不能为空")
        return redirect(url_for('stock_index.manage_stock_index'))

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM stock_index WHERE index_code = ?", (index_code,))
    existing_index = cursor.fetchone()

    if existing_index:
        conn.close()
        flash("该指数代码已存在")
        return redirect(url_for('stock_index.manage_stock_index'))

    try:
        cursor.execute("""
            INSERT INTO stock_index (index_code, index_name, exchange, index_type, index_scale, growth_style, comment)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (index_code, index_name, exchange, index_type, index_scale, growth_style, comment))
        conn.commit()
        conn.close()
        flash(f"指数 {index_name} 创建成功")
    except Exception as e:
        conn.close()
        flash(f"创建指数失败：%s" % str(e))

    return redirect(url_for('stock_index.manage_stock_index'))


@bp.route("/edit", methods=['POST'])
@login_required
def edit_stock_index():
    index_code = request.form.get('index_code', '').strip()
    index_name = request.form.get('index_name', '').strip()
    exchange = request.form.get('exchange', '').strip()
    index_type = request.form.get('index_type', '').strip()
    index_scale = request.form.get('index_scale', '').strip()
    growth_style = request.form.get('growth_style', '').strip()
    comment = request.form.get('comment', '').strip()

    if not index_code or not index_name:
        flash("指数代码和指数名称不能为空")
        return redirect(url_for('stock_index.manage_stock_index'))

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            UPDATE stock_index SET index_name = ?, exchange = ?, index_type = ?, index_scale = ?, growth_style = ?, comment = ?, update_time = CURRENT_TIMESTAMP
            WHERE index_code = ?
        """, (index_name, exchange, index_type, index_scale, growth_style, comment, index_code))
        conn.commit()
        conn.close()
        flash(f"指数 {index_name} 更新成功")
    except Exception as e:
        conn.close()
        flash(f"更新指数失败：%s" % str(e))

    return redirect(url_for('stock_index.manage_stock_index'))


@bp.route("/toggle_status/<string:index_code>", methods=['POST'])
@login_required
def toggle_status(index_code):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT is_del FROM stock_index WHERE index_code = ?", (index_code,))
    index = cursor.fetchone()

    if not index:
        conn.close()
        flash("指数不存在")
        return redirect(url_for('stock_index.manage_stock_index'))

    new_status = 1 if not index['is_del'] else 0
    cursor.execute("UPDATE stock_index SET is_del = ?, update_time = CURRENT_TIMESTAMP WHERE index_code = ?", (new_status, index_code))
    conn.commit()
    conn.close()

    action = "删除" if new_status else "恢复"
    flash(f"指数 {index_code} 已{action}")
    return redirect(url_for('stock_index.manage_stock_index'))


@bp.route("/import", methods=['POST'])
@login_required
def import_stock_index():
    if 'file' not in request.files:
        flash("请选择要导入的文件")
        return redirect(url_for('stock_index.manage_stock_index'))

    file = request.files['file']
    if file.filename == '':
        flash("请选择要导入的文件")
        return redirect(url_for('stock_index.manage_stock_index'))

    if not file.filename.endswith('.csv'):
        flash("仅支持CSV格式文件")
        return redirect(url_for('stock_index.manage_stock_index'))

    data_date = request.form.get('date', '').strip()
    if not data_date:
        flash("请选择数据日期")
        return redirect(url_for('stock_index.manage_stock_index'))

    update_existing = request.form.get('update_existing', '0') == '1'
    import_daily_metrics = request.form.get('update_daily_metrics', '0') == '1'

    try:
        content = file.read().decode('utf-8-sig')
        reader = csv.DictReader(io.StringIO(content))

        conn = get_db_connection()
        cursor = conn.cursor()

        index_success = 0
        index_update = 0
        index_skip = 0
        metrics_success = 0
        metrics_update = 0

        for row in reader:
            index_code = row.get('指数代码', '').strip()
            index_name = row.get('指数名称', '').strip()
            exchange = row.get('交易所', '').strip()

            if not index_code or not index_name:
                continue

            cursor.execute("SELECT * FROM stock_index WHERE index_code = ?", (index_code,))
            existing = cursor.fetchone()

            if existing:
                if update_existing:
                    cursor.execute("""
                        UPDATE stock_index SET index_name = ?, exchange = ?, update_time = CURRENT_TIMESTAMP
                        WHERE index_code = ?
                    """, (index_name, exchange, index_code))
                    index_update += 1
                else:
                    index_skip += 1
            else:
                cursor.execute("""
                    INSERT INTO stock_index (index_code, index_name, exchange)
                    VALUES (?, ?, ?)
                """, (index_code, index_name, exchange))
                index_success += 1

            if import_daily_metrics:
                def safe_float(value):
                    if value is None or value == '':
                        return None
                    try:
                        return float(value)
                    except (ValueError, TypeError):
                        return None
                
                pe_ttm = safe_float(row.get('滚动市盈率', '') or row.get('pe_ttm', ''))
                pe_ttm_percentile = safe_float(row.get('滚动市盈率百分位 (%)', '') or row.get('pe_ttm_percentile', ''))
                pb_ratio = safe_float(row.get('市净率', '') or row.get('pb_ratio', ''))
                pb_ratio_percentile = safe_float(row.get('市净率百分位 (%)', '') or row.get('pb_ratio_percentile', ''))
                pe_static = safe_float(row.get('静态市盈率', '') or row.get('pe_static', ''))
                pe_static_percentile = safe_float(row.get('静态市盈率百分位 (%)', '') or row.get('pe_static_percentile', ''))
                ps_ratio = safe_float(row.get('市销率', '') or row.get('ps_ratio', ''))
                ps_ratio_percentile = safe_float(row.get('市销率百分位', '') or row.get('ps_ratio_percentile', ''))
                dividend_yield = safe_float(row.get('股息率', '') or row.get('dividend_yield', ''))
                dividend_yield_percentile = safe_float(row.get('股息率百分位', '') or row.get('dividend_yield_percentile', ''))
                roe = safe_float(row.get('ROE', '') or row.get('roe', ''))
                data_source = row.get('数据来源', '') or row.get('data_source', '')

                temperature = calculate_stock_index_temperature(pe_ttm_percentile, pb_ratio_percentile)

                cursor.execute("SELECT * FROM stock_index_daily_metrics WHERE index_code = ? AND date = ?", (index_code, data_date))
                existing_metrics = cursor.fetchone()

                if existing_metrics:
                    cursor.execute("""
                        UPDATE stock_index_daily_metrics
                        SET pe_ttm = ?, pe_ttm_percentile = ?, pb_ratio = ?, pb_ratio_percentile = ?,
                            pe_static = ?, pe_static_percentile = ?, ps_ratio = ?, ps_ratio_percentile = ?,
                            dividend_yield = ?, dividend_yield_percentile = ?, temperature = ?,
                            roe = ?, data_source = ?
                        WHERE index_code = ? AND date = ?
                    """, (pe_ttm, pe_ttm_percentile, pb_ratio, pb_ratio_percentile,
                          pe_static, pe_static_percentile, ps_ratio, ps_ratio_percentile,
                          dividend_yield, dividend_yield_percentile, temperature,
                          roe, data_source, index_code, data_date))
                    metrics_update += 1
                else:
                    cursor.execute("""
                        INSERT INTO stock_index_daily_metrics
                        (index_code, date, pe_ttm, pe_ttm_percentile, pb_ratio, pb_ratio_percentile,
                         pe_static, pe_static_percentile, ps_ratio, ps_ratio_percentile,
                         dividend_yield, dividend_yield_percentile, temperature, roe, data_source)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (index_code, data_date, pe_ttm, pe_ttm_percentile, pb_ratio, pb_ratio_percentile,
                          pe_static, pe_static_percentile, ps_ratio, ps_ratio_percentile,
                          dividend_yield, dividend_yield_percentile, temperature, roe, data_source))
                    metrics_success += 1

        conn.commit()
        conn.close()

        message = f"导入完成：指数数据新增 {index_success} 条、更新 {index_update} 条、跳过 {index_skip} 条"
        if import_daily_metrics:
            message += f"；每日指标新增 {metrics_success} 条、更新 {metrics_update} 条"
        flash(message)

    except Exception as e:
        flash(f"导入失败：%s" % str(e))

    return redirect(url_for('stock_index.manage_stock_index'))


@bp.route("/import_json", methods=['POST'])
@login_required
def import_json():
    try:
        data = request.get_json()
        if not data or 'data' not in data or 'date' not in data:
            return jsonify({'success': False, 'message': '缺少必要参数'})
        
        json_data = data['data']
        data_date = data['date']
        default_data_source = data.get('data_source', '4')
        
        if not isinstance(json_data, list):
            return jsonify({'success': False, 'message': '数据必须是JSON数组格式'})
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        index_success = 0
        index_update = 0
        metrics_success = 0
        metrics_update = 0
        
        def safe_float(value):
            if value is None or value == '':
                return None
            try:
                return float(value)
            except (ValueError, TypeError):
                return None
        
        def safe_int(value):
            if value is None or value == '':
                return None
            try:
                return int(value)
            except (ValueError, TypeError):
                return None
        
        for item in json_data:
            index_code = item.get('index_code', '').strip()
            index_name = item.get('index_name', '').strip()
            
            if not index_code or not index_name:
                continue
            
            cursor.execute("SELECT * FROM stock_index WHERE index_code = ?", (index_code,))
            existing = cursor.fetchone()
            
            if existing:
                update_fields = []
                update_values = []
                
                if 'index_name' in item:
                    update_fields.append('index_name = ?')
                    update_values.append(index_name)
                if 'exchange' in item:
                    update_fields.append('exchange = ?')
                    update_values.append(item['exchange'])
                if 'index_type' in item:
                    update_fields.append('index_type = ?')
                    update_values.append(item['index_type'])
                if 'index_scale' in item:
                    update_fields.append('index_scale = ?')
                    update_values.append(item['index_scale'])
                if 'growth_style' in item:
                    update_fields.append('growth_style = ?')
                    update_values.append(item['growth_style'])
                if 'comment' in item:
                    update_fields.append('comment = ?')
                    update_values.append(item['comment'])
                
                if update_fields:
                    update_fields.append('update_time = CURRENT_TIMESTAMP')
                    update_values.append(index_code)
                    update_sql = f"UPDATE stock_index SET {', '.join(update_fields)} WHERE index_code = ?"
                    cursor.execute(update_sql, update_values)
                    index_update += 1
            else:
                insert_fields = ['index_code', 'index_name']
                insert_values = [index_code, index_name]
                
                if 'exchange' in item:
                    insert_fields.append('exchange')
                    insert_values.append(item['exchange'])
                if 'index_type' in item:
                    insert_fields.append('index_type')
                    insert_values.append(item['index_type'])
                if 'index_scale' in item:
                    insert_fields.append('index_scale')
                    insert_values.append(item['index_scale'])
                if 'growth_style' in item:
                    insert_fields.append('growth_style')
                    insert_values.append(item['growth_style'])
                if 'comment' in item:
                    insert_fields.append('comment')
                    insert_values.append(item['comment'])
                
                placeholders = ', '.join(['?' for _ in insert_values])
                insert_sql = f"INSERT INTO stock_index ({', '.join(insert_fields)}) VALUES ({placeholders})"
                cursor.execute(insert_sql, insert_values)
                index_success += 1
            
            cursor.execute("SELECT * FROM stock_index_daily_metrics WHERE index_code = ? AND date = ?", 
                          (index_code, data_date))
            existing_metrics = cursor.fetchone()
            
            metrics_update_fields = []
            metrics_update_values = []
            
            if 'pe_ttm' in item:
                metrics_update_fields.append('pe_ttm = ?')
                metrics_update_values.append(safe_float(item['pe_ttm']))
            if 'pe_ttm_percentile' in item:
                metrics_update_fields.append('pe_ttm_percentile = ?')
                metrics_update_values.append(safe_float(item['pe_ttm_percentile']))
            if 'pb_ratio' in item:
                metrics_update_fields.append('pb_ratio = ?')
                metrics_update_values.append(safe_float(item['pb_ratio']))
            if 'pb_ratio_percentile' in item:
                metrics_update_fields.append('pb_ratio_percentile = ?')
                metrics_update_values.append(safe_float(item['pb_ratio_percentile']))
            if 'pe_static' in item:
                metrics_update_fields.append('pe_static = ?')
                metrics_update_values.append(safe_float(item['pe_static']))
            if 'pe_static_percentile' in item:
                metrics_update_fields.append('pe_static_percentile = ?')
                metrics_update_values.append(safe_float(item['pe_static_percentile']))
            if 'ps_ratio' in item:
                metrics_update_fields.append('ps_ratio = ?')
                metrics_update_values.append(safe_float(item['ps_ratio']))
            if 'ps_ratio_percentile' in item:
                metrics_update_fields.append('ps_ratio_percentile = ?')
                metrics_update_values.append(safe_float(item['ps_ratio_percentile']))
            if 'dividend_yield' in item:
                metrics_update_fields.append('dividend_yield = ?')
                metrics_update_values.append(safe_float(item['dividend_yield']))
            if 'dividend_yield_percentile' in item:
                metrics_update_fields.append('dividend_yield_percentile = ?')
                metrics_update_values.append(safe_float(item['dividend_yield_percentile']))
            if 'roe' in item:
                metrics_update_fields.append('roe = ?')
                metrics_update_values.append(safe_float(item['roe']))
            if 'value_level' in item:
                metrics_update_fields.append('value_level = ?')
                metrics_update_values.append(item['value_level'])
            
            pe_ttm_pct = safe_float(item.get('pe_ttm_percentile')) if 'pe_ttm_percentile' in item else None
            pb_pct = safe_float(item.get('pb_ratio_percentile')) if 'pb_ratio_percentile' in item else None
            if pe_ttm_pct is not None or pb_pct is not None:
                temp_pe = pe_ttm_pct if pe_ttm_pct is not None else 0
                temp_pb = pb_pct if pb_pct is not None else 0
                temp_rule = request.args.get('rule', 'rule2')
                if temp_rule == 'rule1':
                    if pe_ttm_pct is not None:
                        temperature = temp_pe * 0.3 + temp_pb * 0.7
                    else:
                        temperature = temp_pb * 0.7
                else:
                    if pe_ttm_pct is not None:
                        temperature = temp_pe * 0.5 + temp_pb * 0.5
                    else:
                        temperature = temp_pb * 0.5
                metrics_update_fields.append('temperature = ?')
                metrics_update_values.append(temperature)
            
            data_source_val = item.get('data_source') or default_data_source
            metrics_update_fields.append('data_source = ?')
            metrics_update_values.append(data_source_val)
            
            if existing_metrics:
                if metrics_update_fields:
                    metrics_update_values.append(index_code)
                    metrics_update_values.append(data_date)
                    update_sql = f"UPDATE stock_index_daily_metrics SET {', '.join(metrics_update_fields)} WHERE index_code = ? AND date = ?"
                    cursor.execute(update_sql, metrics_update_values)
                    metrics_update += 1
            else:
                insert_fields = ['index_code', 'date']
                insert_values = [index_code, data_date]
                
                if 'pe_ttm' in item:
                    insert_fields.append('pe_ttm')
                    insert_values.append(safe_float(item['pe_ttm']))
                if 'pe_ttm_percentile' in item:
                    insert_fields.append('pe_ttm_percentile')
                    insert_values.append(safe_float(item['pe_ttm_percentile']))
                if 'pb_ratio' in item:
                    insert_fields.append('pb_ratio')
                    insert_values.append(safe_float(item['pb_ratio']))
                if 'pb_ratio_percentile' in item:
                    insert_fields.append('pb_ratio_percentile')
                    insert_values.append(safe_float(item['pb_ratio_percentile']))
                if 'pe_static' in item:
                    insert_fields.append('pe_static')
                    insert_values.append(safe_float(item['pe_static']))
                if 'pe_static_percentile' in item:
                    insert_fields.append('pe_static_percentile')
                    insert_values.append(safe_float(item['pe_static_percentile']))
                if 'ps_ratio' in item:
                    insert_fields.append('ps_ratio')
                    insert_values.append(safe_float(item['ps_ratio']))
                if 'ps_ratio_percentile' in item:
                    insert_fields.append('ps_ratio_percentile')
                    insert_values.append(safe_float(item['ps_ratio_percentile']))
                if 'dividend_yield' in item:
                    insert_fields.append('dividend_yield')
                    insert_values.append(safe_float(item['dividend_yield']))
                if 'dividend_yield_percentile' in item:
                    insert_fields.append('dividend_yield_percentile')
                    insert_values.append(safe_float(item['dividend_yield_percentile']))
                if 'roe' in item:
                    insert_fields.append('roe')
                    insert_values.append(safe_float(item['roe']))
                if 'value_level' in item:
                    insert_fields.append('value_level')
                    insert_values.append(item['value_level'])
                
                pe_ttm_pct = safe_float(item.get('pe_ttm_percentile')) if 'pe_ttm_percentile' in item else None
                pb_pct = safe_float(item.get('pb_ratio_percentile')) if 'pb_ratio_percentile' in item else None
                if pe_ttm_pct is not None or pb_pct is not None:
                    temp_pe = pe_ttm_pct if pe_ttm_pct is not None else 0
                    temp_pb = pb_pct if pb_pct is not None else 0
                    temp_rule = request.args.get('rule', 'rule2')
                    if temp_rule == 'rule1':
                        if pe_ttm_pct is not None:
                            temperature = temp_pe * 0.3 + temp_pb * 0.7
                        else:
                            temperature = temp_pb * 0.7
                    else:
                        if pe_ttm_pct is not None:
                            temperature = temp_pe * 0.5 + temp_pb * 0.5
                        else:
                            temperature = temp_pb * 0.5
                    insert_fields.append('temperature')
                    insert_values.append(temperature)
                
                insert_fields.append('data_source')
                insert_values.append(data_source_val)
                
                placeholders = ', '.join(['?' for _ in insert_values])
                insert_sql = f"INSERT INTO stock_index_daily_metrics ({', '.join(insert_fields)}) VALUES ({placeholders})"
                cursor.execute(insert_sql, insert_values)
                metrics_success += 1
        
        conn.commit()
        conn.close()
        
        message = f"导入完成：指数数据新增 {index_success} 条、更新 {index_update} 条"
        message += f"；每日指标新增 {metrics_success} 条、更新 {metrics_update} 条"
        
        return jsonify({'success': True, 'message': message})
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})


@bp.route("/find_etf/<string:index_code>")
@login_required
def find_etf(index_code):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT id, etf_code, etf_name FROM etf WHERE tracking_index_code LIKE ?", ('%' + index_code + '%',))
    result = cursor.fetchone()
    conn.close()
    
    if result:
        return jsonify({
            'success': True, 
            'etf_id': result['id'],
            'etf_code': result['etf_code'],
            'etf_name': result['etf_name']
        })
    else:
        return jsonify({'success': False, 'message': '未找到相关ETF'})