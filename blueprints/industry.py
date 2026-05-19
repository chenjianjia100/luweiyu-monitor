from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify, Response
import sqlite3
import config
from functools import wraps
from datetime import datetime
import csv
import io
import json
from services.temperature_calc import calculate_industry_temperature
from services.llm_service import fetch_and_parse_industry_data
from agents.industry_data_extraction import stream as extraction_stream
from enums.industry_enums import DataSourceEnum, ValueLevelEnum

bp = Blueprint('industry', __name__, url_prefix='/industry')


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
def manage_industry():
    latest = request.args.get('latest', '0') == '1'
    sort_by = request.args.get('sort_by', 'industry_code')
    sort_order = request.args.get('sort_order', 'asc')

    conn = get_db_connection()
    cursor = conn.cursor()

    if latest:
        cursor.execute("SELECT MAX(date) as latest_date FROM industry_daily_metrics")
        result = cursor.fetchone()
        filter_date = result['latest_date'] if result and result['latest_date'] else datetime.now().strftime('%Y-%m-%d')
    else:
        filter_date = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))

    order_by = "i.industry_code" if sort_by == 'industry_code' else "d.temperature"
    order_dir = "ASC" if sort_order == 'asc' else "DESC"

    cursor.execute(f"""
        SELECT i.id, i.industry_code, i.industry_name, i.is_del,
               d.component_count, d.static_pe, d.static_pe_percentile,
               d.ttm_pe, d.ttm_pe_percentile, d.pb_ratio, d.pb_ratio_percentile,
               d.static_dividend_yield, d.static_dividend_yield_percentile, d.temperature, 
               d.roe, d.data_source,
               d.ps_ratio, d.ps_ratio_percentile, d.ev_to_ebitda, d.ev_to_ebitda_percentile,
               d.peg_ratio, d.pcf_ratio, d.pcf_ratio_percentile, d.value_level, d.date
        FROM industry i
        LEFT JOIN industry_daily_metrics d ON i.industry_code = d.industry_code AND d.date = ?
        WHERE i.is_del = 0
        ORDER BY {order_by} {order_dir}
    """, (filter_date,))

    industries = cursor.fetchall()
    conn.close()

    industry_list = []
    for row in industries:
        industry_list.append({
            'id': row['id'],
            'industry_code': row['industry_code'],
            'industry_name': row['industry_name'],
            'static_pe': round(row['static_pe'], 2) if row['static_pe'] else '-',
            'static_pe_percentile': round(row['static_pe_percentile'], 2) if row['static_pe_percentile'] else '-',
            'ttm_pe': round(row['ttm_pe'], 2) if row['ttm_pe'] else '-',
            'ttm_pe_percentile': round(row['ttm_pe_percentile'], 2) if row['ttm_pe_percentile'] else '-',
            'pb_ratio': round(row['pb_ratio'], 2) if row['pb_ratio'] else '-',
            'pb_ratio_percentile': round(row['pb_ratio_percentile'], 2) if row['pb_ratio_percentile'] else '-',
            'static_dividend_yield': round(row['static_dividend_yield'], 2) if row['static_dividend_yield'] else '-',
            'static_dividend_yield_percentile': round(row['static_dividend_yield_percentile'], 2) if row['static_dividend_yield_percentile'] else '-',
            'temperature': round(row['temperature'], 2) if row['temperature'] else '-',
            'roe': round(row['roe'], 2) if row['roe'] else '-',
            'data_source': DataSourceEnum.get_label(row['data_source'], '-') if row['data_source'] else '-',
            'ps_ratio': round(row['ps_ratio'], 2) if row['ps_ratio'] else '-',
            'ps_ratio_percentile': round(row['ps_ratio_percentile'], 2) if row['ps_ratio_percentile'] else '-',
            'ev_to_ebitda': round(row['ev_to_ebitda'], 2) if row['ev_to_ebitda'] else '-',
            'ev_to_ebitda_percentile': round(row['ev_to_ebitda_percentile'], 2) if row['ev_to_ebitda_percentile'] else '-',
            'peg_ratio': round(row['peg_ratio'], 2) if row['peg_ratio'] else '-',
            'pcf_ratio': round(row['pcf_ratio'], 2) if row['pcf_ratio'] else '-',
            'pcf_ratio_percentile': round(row['pcf_ratio_percentile'], 2) if row['pcf_ratio_percentile'] else '-',
            'value_level': row['value_level'] if row['value_level'] else '-',
            'metrics_date': row['date'] if row['date'] else '-'
        })

    return render_template("industry/manage.html", industries=industry_list, filter_date=filter_date,
                          sort_by=sort_by, sort_order=sort_order)


@bp.route("/thermometer")
def thermometer():
    latest = request.args.get('latest', '0') == '1'
    filter_name = request.args.get('name', '').strip()

    conn = get_db_connection()
    cursor = conn.cursor()

    if latest:
        cursor.execute("SELECT MAX(date) as latest_date FROM industry_daily_metrics")
        result = cursor.fetchone()
        filter_date = result['latest_date'] if result and result['latest_date'] else datetime.now().strftime('%Y-%m-%d')
    else:
        filter_date = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
        cursor.execute("SELECT MAX(date) as latest_date FROM industry_daily_metrics WHERE date <= ?", (filter_date,))
        result = cursor.fetchone()
        if result and result['latest_date']:
            filter_date = result['latest_date']

    if filter_name:
        cursor.execute("""
            SELECT i.industry_code, i.industry_name,
                   d.ttm_pe, d.ttm_pe_percentile, d.pb_ratio, d.pb_ratio_percentile,
                   d.static_dividend_yield, d.static_dividend_yield_percentile, d.temperature, d.date,
                   d.static_pe, d.static_pe_percentile, d.value_level
            FROM industry i
            LEFT JOIN industry_daily_metrics d ON i.industry_code = d.industry_code AND d.date = ?
            WHERE i.is_del = 0 AND (i.industry_name LIKE ? OR i.industry_code LIKE ?)
            ORDER BY d.temperature ASC NULLS LAST
        """, (filter_date, f'%{filter_name}%', f'%{filter_name}%'))
    else:
        cursor.execute("""
            SELECT i.industry_code, i.industry_name,
                   d.ttm_pe, d.ttm_pe_percentile, d.pb_ratio, d.pb_ratio_percentile,
                   d.static_dividend_yield, d.static_dividend_yield_percentile, d.temperature, d.date,
                   d.static_pe, d.static_pe_percentile, d.value_level
            FROM industry i
            LEFT JOIN industry_daily_metrics d ON i.industry_code = d.industry_code AND d.date = ?
            WHERE i.is_del = 0
            ORDER BY d.temperature ASC NULLS LAST
        """, (filter_date,))

    industries = cursor.fetchall()
    conn.close()

    industry_list = []
    for row in industries:
        temp = row['temperature']
        
        # 温度等级判断（考虑空值情况）
        if temp is None:
            temp_class = ''
            temp_display = '--'
        else:
            temp_class = 'temp-cold' if temp <= 30 else ('temp-cool' if temp <= 50 else ('temp-warm' if temp <= 70 else 'temp-hot'))
            temp_display = round(temp, 0)
        
        # 估值等级着色
        value_level = row['value_level']
        value_level_class = ''
        if value_level == '极低':
            value_level_class = 'value-very-low'
        elif value_level == '较低':
            value_level_class = 'value-low'
        elif value_level == '适中':
            value_level_class = 'value-medium'
        elif value_level == '较高':
            value_level_class = 'value-high'
        elif value_level == '极高':
            value_level_class = 'value-very-high'

        industry_list.append({
            'industry_code': row['industry_code'],
            'industry_name': row['industry_name'],
            'temperature': temp_display,
            'temp_class': temp_class,
            'temp_trend': 'up' if temp and temp > 50 else 'down' if temp and temp < 30 else 'neutral',
            'ttm_pe': round(row['ttm_pe'], 2) if row['ttm_pe'] else '-',
            'ttm_pe_percentile': round(row['ttm_pe_percentile'], 2) if row['ttm_pe_percentile'] else '-',
            'pb': round(row['pb_ratio'], 2) if row['pb_ratio'] else '-',
            'pb_ratio_percentile': round(row['pb_ratio_percentile'], 2) if row['pb_ratio_percentile'] else '-',
            'dividend_yield': round(row['static_dividend_yield'], 2) if row['static_dividend_yield'] else '-',
            'dividend_yield_percentile': round(row['static_dividend_yield_percentile'], 2) if row['static_dividend_yield_percentile'] else '-',
            'static_pe': round(row['static_pe'], 2) if row['static_pe'] else '-',
            'static_pe_percentile': round(row['static_pe_percentile'], 2) if row['static_pe_percentile'] else '-',
            'value_level': value_level if value_level else '-',
            'value_level_class': value_level_class
        })

    return render_template("industry/thermometer.html", industries=industry_list, filter_date=filter_date, filter_name=filter_name)


@bp.route("/calculate_temperature", methods=['POST'])
@login_required
def calculate_temperature():
    data_date = request.form.get('date')
    data_source_label = request.form.get('data_source', '')
    rule = request.form.get('rule', 'rule1')
    
    if not data_date:
        flash("请选择数据日期")
        return redirect(url_for('industry.manage_industry'))
    
    # 将中文数据来源转换为枚举索引值
    data_source = ''
    if data_source_label:
        for enum_value in DataSourceEnum:
            if enum_value.label == data_source_label:
                data_source = enum_value.value
                break
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        query = """
            SELECT id, ttm_pe_percentile, static_pe_percentile, pb_ratio_percentile
            FROM industry_daily_metrics
            WHERE date = ?
        """
        params = [data_date]
        
        if data_source and data_source != '':
            query += " AND data_source = ?"
            params.append(data_source)
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        if not rows:
            flash("未找到符合条件的数据，请检查日期和数据来源设置")
            conn.close()
            return redirect(url_for('industry.manage_industry'))
        
        count = 0
        skipped_count = 0
        for row in rows:
            id_val = row['id']
            ttm_pe_pct = row['ttm_pe_percentile']
            static_pe_pct = row['static_pe_percentile']
            pb_pct = row['pb_ratio_percentile']
            
            if pb_pct is None or pb_pct == '':
                skipped_count += 1
                continue
                
            if rule == 'rule1':
                # 规则1：滚动市盈率百分位×0.3 + PB百分位×0.7
                if ttm_pe_pct is not None and ttm_pe_pct != '':
                    temperature = ttm_pe_pct * 0.3 + pb_pct * 0.7
                else:
                    temperature = pb_pct * 0.7
            else:
                # 规则2：市盈率百分位×0.3 + PB百分位×0.7
                if static_pe_pct is not None and static_pe_pct != '':
                    temperature = static_pe_pct * 0.3 + pb_pct * 0.7
                else:
                    temperature = pb_pct * 0.7
            
            temperature = round(temperature, 2)
            
            cursor.execute("""
                UPDATE industry_daily_metrics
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
    
    return redirect(url_for('industry.manage_industry'))


@bp.route("/fetch")
@login_required
def fetch_page():
    current_date = datetime.now().strftime('%Y-%m-%d')
    
    # 获取所有LLM模型
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM llm")
    llms = cursor.fetchall()
    conn.close()
    
    return render_template("industry/fetch_data.html", current_date=current_date, llms=llms)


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
        raw_data, data = fetch_and_parse_industry_data()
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
        industry_data = req_data.get('data', [])
        data_date = req_data.get('date', datetime.now().strftime('%Y-%m-%d'))

        conn = get_db_connection()
        cursor = conn.cursor()

        industry_added = 0
        industry_updated = 0
        metrics_added = 0
        metrics_updated = 0

        for item in industry_data:
            industry_code = item.get('industry_code', '').strip()
            industry_name = item.get('industry_name', '').strip()

            # 辅助函数：安全获取数值，缺失返回None
            def safe_float(value):
                if value is None or value == '':
                    return None
                try:
                    return float(value)
                except (ValueError, TypeError):
                    return None

            if not industry_code or not industry_name:
                continue

            cursor.execute("SELECT * FROM industry WHERE industry_code = ?", (industry_code,))
            existing = cursor.fetchone()

            if existing:
                cursor.execute("""
                    UPDATE industry SET industry_name = ?, update_time = CURRENT_TIMESTAMP
                    WHERE industry_code = ?
                """, (industry_name, industry_code))
                industry_updated += 1
            else:
                cursor.execute("""
                    INSERT INTO industry (industry_code, industry_name)
                    VALUES (?, ?)
                """, (industry_code, industry_name))
                industry_added += 1

            ttm_pe = safe_float(item.get('ttm_pe'))
            ttm_pe_percentile = safe_float(item.get('ttm_pe_percentile'))
            pb_ratio = safe_float(item.get('pb_ratio'))
            pb_ratio_percentile = safe_float(item.get('pb_ratio_percentile'))
            static_dividend_yield = safe_float(item.get('static_dividend_yield'))
            static_dividend_yield_percentile = safe_float(item.get('static_dividend_yield_percentile'))
            roe = safe_float(item.get('roe'))
            data_source = item.get('data_source') or data_source
            ps_ratio = safe_float(item.get('ps_ratio'))
            ps_ratio_percentile = safe_float(item.get('ps_ratio_percentile'))
            ev_to_ebitda = safe_float(item.get('ev_to_ebitda'))
            ev_to_ebitda_percentile = safe_float(item.get('ev_to_ebitda_percentile'))
            peg_ratio = safe_float(item.get('peg_ratio'))
            pcf_ratio = safe_float(item.get('pcf_ratio'))
            pcf_ratio_percentile = safe_float(item.get('pcf_ratio_percentile'))
            value_level = item.get('value_level', None)

            temperature = calculate_industry_temperature(ttm_pe_percentile, pb_ratio_percentile)

            cursor.execute("SELECT * FROM industry_daily_metrics WHERE industry_code = ? AND date = ?", (industry_code, data_date))
            existing_metrics = cursor.fetchone()

            if existing_metrics:
                cursor.execute("""
                    UPDATE industry_daily_metrics
                    SET ttm_pe = ?, ttm_pe_percentile = ?, pb_ratio = ?, pb_ratio_percentile = ?,
                        static_dividend_yield = ?, static_dividend_yield_percentile = ?, temperature = ?,
                        roe = ?, data_source = ?, ps_ratio = ?, ps_ratio_percentile = ?,
                        ev_to_ebitda = ?, ev_to_ebitda_percentile = ?, peg_ratio = ?,
                        pcf_ratio = ?, pcf_ratio_percentile = ?, value_level = ?
                    WHERE industry_code = ? AND date = ?
                """, (ttm_pe, ttm_pe_percentile, pb_ratio, pb_ratio_percentile,
                      static_dividend_yield, static_dividend_yield_percentile, temperature,
                      roe, data_source, ps_ratio, ps_ratio_percentile,
                      ev_to_ebitda, ev_to_ebitda_percentile, peg_ratio,
                      pcf_ratio, pcf_ratio_percentile, value_level, industry_code, data_date))
                metrics_updated += 1
            else:
                cursor.execute("""
                    INSERT INTO industry_daily_metrics
                    (industry_code, date, ttm_pe, ttm_pe_percentile, pb_ratio, pb_ratio_percentile,
                     static_dividend_yield, static_dividend_yield_percentile, temperature, roe, data_source,
                     ps_ratio, ps_ratio_percentile, ev_to_ebitda, ev_to_ebitda_percentile,
                     peg_ratio, pcf_ratio, pcf_ratio_percentile, value_level)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (industry_code, data_date, ttm_pe, ttm_pe_percentile, pb_ratio, pb_ratio_percentile,
                      static_dividend_yield, static_dividend_yield_percentile, temperature, roe, data_source,
                      ps_ratio, ps_ratio_percentile, ev_to_ebitda, ev_to_ebitda_percentile,
                      peg_ratio, pcf_ratio, pcf_ratio_percentile, value_level))
                metrics_added += 1

        conn.commit()
        conn.close()

        return jsonify({
            'success': True,
            'industry_added': industry_added,
            'industry_updated': industry_updated,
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
def add_industry():
    industry_code = request.form.get('industry_code', '').strip()
    industry_name = request.form.get('industry_name', '').strip()

    if not industry_code or not industry_name:
        flash("行业代码和行业名称不能为空")
        return redirect(url_for('industry.manage_industry'))

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM industry WHERE industry_code = ?", (industry_code,))
    existing_industry = cursor.fetchone()

    if existing_industry:
        conn.close()
        flash("该行业代码已存在")
        return redirect(url_for('industry.manage_industry'))

    try:
        cursor.execute("""
            INSERT INTO industry (industry_code, industry_name)
            VALUES (?, ?)
        """, (industry_code, industry_name))
        conn.commit()
        conn.close()
        flash(f"行业 {industry_name} 创建成功")
    except Exception as e:
        conn.close()
        flash(f"创建行业失败：%s" % str(e))

    return redirect(url_for('industry.manage_industry'))


@bp.route("/edit", methods=['POST'])
@login_required
def edit_industry():
    industry_code = request.form.get('industry_code', '').strip()
    industry_name = request.form.get('industry_name', '').strip()

    if not industry_code or not industry_name:
        flash("行业代码和行业名称不能为空")
        return redirect(url_for('industry.manage_industry'))

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            UPDATE industry SET industry_name = ?, update_time = CURRENT_TIMESTAMP
            WHERE industry_code = ?
        """, (industry_name, industry_code))
        conn.commit()
        conn.close()
        flash(f"行业 {industry_name} 更新成功")
    except Exception as e:
        conn.close()
        flash(f"更新行业失败：%s" % str(e))

    return redirect(url_for('industry.manage_industry'))


@bp.route("/toggle_status/<string:industry_code>", methods=['POST'])
@login_required
def toggle_status(industry_code):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT is_del FROM industry WHERE industry_code = ?", (industry_code,))
    industry = cursor.fetchone()

    if not industry:
        conn.close()
        flash("行业不存在")
        return redirect(url_for('industry.manage_industry'))

    new_status = 1 if not industry['is_del'] else 0
    cursor.execute("UPDATE industry SET is_del = ?, update_time = CURRENT_TIMESTAMP WHERE industry_code = ?", (new_status, industry_code))
    conn.commit()
    conn.close()

    action = "删除" if new_status else "恢复"
    flash(f"行业 {industry_code} 已{action}")
    return redirect(url_for('industry.manage_industry'))


@bp.route("/import", methods=['POST'])
@login_required
def import_industry():
    if 'file' not in request.files:
        flash("请选择要导入的文件")
        return redirect(url_for('industry.manage_industry'))

    file = request.files['file']
    if file.filename == '':
        flash("请选择要导入的文件")
        return redirect(url_for('industry.manage_industry'))

    if not file.filename.endswith('.csv'):
        flash("仅支持CSV格式文件")
        return redirect(url_for('industry.manage_industry'))

    data_date = request.form.get('date', '').strip()
    if not data_date:
        flash("请选择数据日期")
        return redirect(url_for('industry.manage_industry'))

    update_existing = request.form.get('update_existing', '0') == '1'
    import_daily_metrics = request.form.get('update_daily_metrics', '0') == '1'

    try:
        content = file.read().decode('utf-8-sig')
        reader = csv.DictReader(io.StringIO(content))

        conn = get_db_connection()
        cursor = conn.cursor()

        industry_success = 0
        industry_update = 0
        industry_skip = 0
        metrics_success = 0
        metrics_update = 0

        for row in reader:
            industry_code = row.get('行业代码', '').strip()
            industry_name = row.get('行业名称', '').strip()
            component_count_str = row.get('成分数量', '').strip()
            
            if not industry_code or not industry_name:
                continue
            
            try:
                component_count = int(component_count_str) if component_count_str else 0
            except ValueError:
                component_count = 0

            cursor.execute("SELECT * FROM industry WHERE industry_code = ?", (industry_code,))
            existing = cursor.fetchone()

            if existing:
                if update_existing:
                    cursor.execute("""
                        UPDATE industry SET industry_name = ?, update_time = CURRENT_TIMESTAMP
                        WHERE industry_code = ?
                    """, (industry_name, industry_code))
                    industry_update += 1
                else:
                    industry_skip += 1
            else:
                cursor.execute("""
                    INSERT INTO industry (industry_code, industry_name)
                    VALUES (?, ?)
                """, (industry_code, industry_name))
                industry_success += 1

            if import_daily_metrics:
                # 辅助函数：安全获取数值，缺失返回None
                def safe_float(value):
                    if value is None or value == '':
                        return None
                    try:
                        return float(value)
                    except (ValueError, TypeError):
                        return None
                
                static_pe = safe_float(row.get('静态市盈率', '') or row.get('static_pe', ''))
                static_pe_percentile = safe_float(row.get('静态市盈率百分位 (%)', '') or row.get('static_pe_percentile', ''))
                ttm_pe = safe_float(row.get('滚动市盈率 (TTM)', '') or row.get('ttm_pe', ''))
                ttm_pe_percentile = safe_float(row.get('滚动市盈率百分位 (%)', '') or row.get('ttm_pe_percentile', ''))
                pb_ratio = safe_float(row.get('市净率', '') or row.get('pb_ratio', ''))
                pb_ratio_percentile = safe_float(row.get('市净率百分位 (%)', '') or row.get('pb_ratio_percentile', ''))
                static_dividend_yield = safe_float(row.get('静态股息率', '') or row.get('static_dividend_yield', ''))
                static_dividend_yield_percentile = safe_float(row.get('静态股息率百分位 (%)', '') or row.get('static_dividend_yield_percentile', ''))
                roe = safe_float(row.get('ROE', '') or row.get('roe', ''))
                data_source = row.get('数据来源', '') or row.get('data_source', '')
                ps_ratio = safe_float(row.get('市销率', '') or row.get('ps_ratio', ''))
                ps_ratio_percentile = safe_float(row.get('市销率百分位', '') or row.get('ps_ratio_percentile', ''))
                ev_to_ebitda = safe_float(row.get('EV/EBITDA', '') or row.get('ev_to_ebitda', ''))
                ev_to_ebitda_percentile = safe_float(row.get('EV/EBITDA百分位', '') or row.get('ev_to_ebitda_percentile', ''))
                peg_ratio = safe_float(row.get('PEG比率', '') or row.get('peg_ratio', ''))
                pcf_ratio = safe_float(row.get('市现率', '') or row.get('pcf_ratio', ''))
                pcf_ratio_percentile = safe_float(row.get('市现率百分位', '') or row.get('pcf_ratio_percentile', ''))
                value_level = row.get('估值', '') or row.get('value_level', None)

                temperature = calculate_industry_temperature(ttm_pe_percentile, pb_ratio_percentile, w1=0.3, w2=0.7)

                cursor.execute("SELECT * FROM industry_daily_metrics WHERE industry_code = ? AND date = ?", (industry_code, data_date))
                existing_metrics = cursor.fetchone()

                if existing_metrics:
                    cursor.execute("""
                        UPDATE industry_daily_metrics
                        SET component_count = ?, static_pe = ?, static_pe_percentile = ?,
                            ttm_pe = ?, ttm_pe_percentile = ?, pb_ratio = ?, pb_ratio_percentile = ?,
                            static_dividend_yield = ?, static_dividend_yield_percentile = ?, temperature = ?,
                            roe = ?, data_source = ?, ps_ratio = ?, ps_ratio_percentile = ?,
                            ev_to_ebitda = ?, ev_to_ebitda_percentile = ?, peg_ratio = ?,
                            pcf_ratio = ?, pcf_ratio_percentile = ?, value_level = ?
                        WHERE industry_code = ? AND date = ?
                    """, (component_count, static_pe, static_pe_percentile, ttm_pe, ttm_pe_percentile,
                          pb_ratio, pb_ratio_percentile, static_dividend_yield, static_dividend_yield_percentile,
                          temperature, roe, data_source, ps_ratio, ps_ratio_percentile,
                          ev_to_ebitda, ev_to_ebitda_percentile, peg_ratio,
                          pcf_ratio, pcf_ratio_percentile, value_level, industry_code, data_date))
                    metrics_update += 1
                else:
                    cursor.execute("""
                        INSERT INTO industry_daily_metrics
                        (industry_code, date, component_count, static_pe, static_pe_percentile,
                         ttm_pe, ttm_pe_percentile, pb_ratio, pb_ratio_percentile,
                         static_dividend_yield, static_dividend_yield_percentile, temperature, roe, data_source,
                         ps_ratio, ps_ratio_percentile, ev_to_ebitda, ev_to_ebitda_percentile,
                         peg_ratio, pcf_ratio, pcf_ratio_percentile, value_level)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (industry_code, data_date, component_count, static_pe, static_pe_percentile,
                          ttm_pe, ttm_pe_percentile, pb_ratio, pb_ratio_percentile,
                          static_dividend_yield, static_dividend_yield_percentile, temperature, roe, data_source,
                          ps_ratio, ps_ratio_percentile, ev_to_ebitda, ev_to_ebitda_percentile,
                          peg_ratio, pcf_ratio, pcf_ratio_percentile, value_level))
                    metrics_success += 1

        conn.commit()
        conn.close()

        message = f"导入完成：行业数据新增 {industry_success} 条、更新 {industry_update} 条、跳过 {industry_skip} 条"
        if import_daily_metrics:
            message += f"；每日指标新增 {metrics_success} 条、更新 {metrics_update} 条"
        flash(message)

    except Exception as e:
        flash(f"导入失败：%s" % str(e))

    return redirect(url_for('industry.manage_industry'))


@bp.route("/import_json", methods=['POST'])
@login_required
def import_json():
    """
    从JSON数据导入行业指标数据
    接收前端传来的JSON数组，保存到数据库
    """
    try:
        data = request.get_json()
        if not data or 'data' not in data or 'date' not in data:
            return jsonify({'success': False, 'message': '缺少必要参数'})
        
        json_data = data['data']
        data_date = data['date']
        data_source = data.get('data_source', '4')
        
        if not isinstance(json_data, list):
            return jsonify({'success': False, 'message': '数据必须是JSON数组格式'})
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        industry_success = 0
        industry_update = 0
        industry_skip = 0
        metrics_success = 0
        metrics_update = 0
        
        for item in json_data:
            industry_code = item.get('industry_code', '').strip()
            industry_name = item.get('industry_name', '').strip()
            
            # 辅助函数：安全获取数值，缺失返回None
            def safe_float(value):
                if value is None or value == '':
                    return None
                try:
                    return float(value)
                except (ValueError, TypeError):
                    return None
            
            # 辅助函数：安全获取整数，缺失返回None
            def safe_int(value):
                if value is None or value == '':
                    return None
                try:
                    return int(value)
                except (ValueError, TypeError):
                    return None
            
            component_count = safe_int(item.get('component_count'))
            
            if not industry_code or not industry_name:
                continue
            
            # 处理行业基本信息
            cursor.execute("SELECT * FROM industry WHERE industry_code = ?", (industry_code,))
            existing = cursor.fetchone()
            
            if existing:
                # 更新行业名称
                cursor.execute("""
                    UPDATE industry SET industry_name = ?, update_time = CURRENT_TIMESTAMP
                    WHERE industry_code = ?
                """, (industry_name, industry_code))
                industry_update += 1
            else:
                cursor.execute("""
                    INSERT INTO industry (industry_code, industry_name)
                    VALUES (?, ?)
                """, (industry_code, industry_name))
                industry_success += 1
            
            # 处理每日指标数据
            static_pe = safe_float(item.get('static_pe'))
            static_pe_percentile = safe_float(item.get('static_pe_percentile'))
            ttm_pe = safe_float(item.get('ttm_pe'))
            ttm_pe_percentile = safe_float(item.get('ttm_pe_percentile'))
            pb_ratio = safe_float(item.get('pb_ratio'))
            pb_ratio_percentile = safe_float(item.get('pb_ratio_percentile'))
            static_dividend_yield = safe_float(item.get('static_dividend_yield'))
            static_dividend_yield_percentile = safe_float(item.get('static_dividend_yield_percentile'))
            roe = safe_float(item.get('roe'))
            data_source = item.get('data_source') or data_source
            ps_ratio = safe_float(item.get('ps_ratio'))
            ps_ratio_percentile = safe_float(item.get('ps_ratio_percentile'))
            ev_to_ebitda = safe_float(item.get('ev_to_ebitda'))
            ev_to_ebitda_percentile = safe_float(item.get('ev_to_ebitda_percentile'))
            peg_ratio = safe_float(item.get('peg_ratio'))
            pcf_ratio = safe_float(item.get('pcf_ratio'))
            pcf_ratio_percentile = safe_float(item.get('pcf_ratio_percentile'))
            # 直接保存中文估值等级
            value_level = item.get('value_level', None)
            
            # 计算温度
            temperature = calculate_industry_temperature(ttm_pe_percentile, pb_ratio_percentile, w1=0.3, w2=0.7)
            
            cursor.execute("SELECT * FROM industry_daily_metrics WHERE industry_code = ? AND date = ?", 
                          (industry_code, data_date))
            existing_metrics = cursor.fetchone()
            
            if existing_metrics:
                cursor.execute("""
                    UPDATE industry_daily_metrics
                    SET component_count = ?, static_pe = ?, static_pe_percentile = ?,
                        ttm_pe = ?, ttm_pe_percentile = ?, pb_ratio = ?, pb_ratio_percentile = ?,
                        static_dividend_yield = ?, static_dividend_yield_percentile = ?, temperature = ?,
                        roe = ?, data_source = ?, ps_ratio = ?, ps_ratio_percentile = ?,
                        ev_to_ebitda = ?, ev_to_ebitda_percentile = ?, peg_ratio = ?,
                        pcf_ratio = ?, pcf_ratio_percentile = ?, value_level = ?
                    WHERE industry_code = ? AND date = ?
                """, (component_count, static_pe, static_pe_percentile, ttm_pe, ttm_pe_percentile,
                      pb_ratio, pb_ratio_percentile, static_dividend_yield, static_dividend_yield_percentile,
                      temperature, roe, data_source, ps_ratio, ps_ratio_percentile,
                      ev_to_ebitda, ev_to_ebitda_percentile, peg_ratio,
                      pcf_ratio, pcf_ratio_percentile, value_level, industry_code, data_date))
                metrics_update += 1
            else:
                cursor.execute("""
                    INSERT INTO industry_daily_metrics
                    (industry_code, date, component_count, static_pe, static_pe_percentile,
                     ttm_pe, ttm_pe_percentile, pb_ratio, pb_ratio_percentile,
                     static_dividend_yield, static_dividend_yield_percentile, temperature, roe, data_source,
                     ps_ratio, ps_ratio_percentile, ev_to_ebitda, ev_to_ebitda_percentile,
                     peg_ratio, pcf_ratio, pcf_ratio_percentile, value_level)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (industry_code, data_date, component_count, static_pe, static_pe_percentile,
                      ttm_pe, ttm_pe_percentile, pb_ratio, pb_ratio_percentile,
                      static_dividend_yield, static_dividend_yield_percentile, temperature, roe, data_source,
                      ps_ratio, ps_ratio_percentile, ev_to_ebitda, ev_to_ebitda_percentile,
                      peg_ratio, pcf_ratio, pcf_ratio_percentile, value_level))
                metrics_success += 1
        
        conn.commit()
        conn.close()
        
        message = f"导入完成：行业数据新增 {industry_success} 条、更新 {industry_update} 条"
        message += f"；每日指标新增 {metrics_success} 条、更新 {metrics_update} 条"
        
        return jsonify({'success': True, 'message': message})
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})


@bp.route("/find_etf/<string:industry_code>", methods=['GET'])
@login_required
def find_etf(industry_code):
    """
    根据行业代码查找跟踪该行业指数的ETF
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 根据行业代码查找对应的ETF（通过跟踪指数字段匹配）
        cursor.execute("""
            SELECT id, etf_code, etf_name, tracking_index_code 
            FROM etf 
            WHERE is_del = 0 AND tracking_index_code LIKE ?
            LIMIT 1
        """, (f'%{industry_code}%',))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return jsonify({
                'success': True,
                'etf_id': result['id'],
                'etf_code': result['etf_code'],
                'etf_name': result['etf_name'],
                'tracking_index_code': result['tracking_index_code']
            })
        else:
            return jsonify({'success': False, 'message': '未找到跟踪该行业指数的ETF'})
            
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})