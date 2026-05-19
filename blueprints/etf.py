import sqlite3
import random
import string
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from decorators import login_required
from config import DB_PATH

bp = Blueprint('etf', __name__, url_prefix='/etf')


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@bp.route("/")
@login_required
def manage_etf():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, etf_code, etf_name, tracking_index_code,
               level_1_industry, level_2_industry, fund_company,
               establish_date, management_fee, custody_fee, remark, create_time
        FROM etf
        WHERE is_del = 0
        ORDER BY create_time DESC
    """)
    etfs = cursor.fetchall()
    conn.close()
    return render_template("etf/manage.html", etfs=etfs)


@bp.route("/detail/<int:etf_id>")
@login_required
def etf_detail(etf_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM etf WHERE id = ? AND is_del = 0", (etf_id,))
    etf = cursor.fetchone()
    
    if not etf:
        flash('ETF不存在')
        conn.close()
        return redirect(url_for('etf.manage_etf'))
    
    cursor.execute("""
        SELECT * FROM etf_daily_metrics
        WHERE etf_id = ? AND is_del = 0
        ORDER BY trade_date DESC
    """, (etf_id,))
    metrics = cursor.fetchall()
    conn.close()
    
    metrics_data = []
    for m in metrics:
        def safe_get(row, key):
            try:
                return row[key]
            except (IndexError, KeyError):
                return None
        
        metrics_data.append({
            'id': safe_get(m, 'id'),
            'trade_date': safe_get(m, 'trade_date'),
            'open_price': safe_get(m, 'open_price'),
            'high_price': safe_get(m, 'high_price'),
            'low_price': safe_get(m, 'low_price'),
            'close_price': safe_get(m, 'close_price'),
            'preclose_price': safe_get(m, 'preclose_price'),
            'volume': safe_get(m, 'volume'),
            'trading_volume': safe_get(m, 'trading_volume'),
            'daily_change_percent': safe_get(m, 'daily_change_percent'),
            'turnover_rate': safe_get(m, 'turnover_rate'),
            'fund_scale': safe_get(m, 'fund_scale'),
            'iopv': safe_get(m, 'iopv'),
            'premium_discount_rate': safe_get(m, 'premium_discount_percent'),
            'pe_ttm': safe_get(m, 'ttm_pe'),
            'pb': safe_get(m, 'pb_ratio'),
            'pe_percentile_5y': safe_get(m, 'pe_percentile_5y'),
            'dividend_yield': safe_get(m, 'dividend_yield'),
            'avg_turnover_20d': safe_get(m, 'avg_volume_20d'),
            'return_1m': safe_get(m, 'return_1m'),
            'return_3m': safe_get(m, 'return_3m'),
            'return_1y': safe_get(m, 'return_1y'),
            'max_drawdown_1y': safe_get(m, 'max_drawdown_1y')
        })
    
    return render_template("etf/detail.html", etf=etf, metrics=metrics_data)


@bp.route("/add", methods=['POST'])
@login_required
def add_etf():
    etf_code = request.form.get('etf_code', '').strip()
    etf_name = request.form.get('etf_name', '').strip()
    tracking_index_code = request.form.get('tracking_index_code', '').strip()
    level_1_industry = request.form.get('level_1_industry', '').strip()
    level_2_industry = request.form.get('level_2_industry', '').strip()
    fund_company = request.form.get('fund_company', '').strip()
    establish_date = request.form.get('establish_date', '').strip()
    management_fee = request.form.get('management_fee', '').strip()
    custody_fee = request.form.get('custody_fee', '').strip()
    remark = request.form.get('remark', '').strip()

    if not etf_code or not etf_name:
        flash("ETF代码和名称不能为空")
        return redirect(url_for('etf.manage_etf'))

    try:
        management_fee = float(management_fee) if management_fee else None
        custody_fee = float(custody_fee) if custody_fee else None
    except ValueError:
        flash("费用格式错误")
        return redirect(url_for('etf.manage_etf'))

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT id FROM etf WHERE etf_code = ? AND is_del = 0", (etf_code,))
        if cursor.fetchone():
            flash("ETF代码已存在")
            conn.close()
            return redirect(url_for('etf.manage_etf'))

        cursor.execute("SELECT id FROM etf WHERE etf_code = ? AND is_del = 1", (etf_code,))
        deleted_record = cursor.fetchone()
        if deleted_record:
            cursor.execute("""
                UPDATE etf
                SET is_del = 0, etf_name = ?, tracking_index_code = ?,
                    level_1_industry = ?, level_2_industry = ?, fund_company = ?,
                    establish_date = ?, management_fee = ?, custody_fee = ?,
                    remark = ?, update_time = ?, update_user = ?
                WHERE id = ?
            """, (etf_name, tracking_index_code, level_1_industry, level_2_industry,
                  fund_company, establish_date or None, management_fee, custody_fee,
                  remark, datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                  datetime.now().strftime('%Y-%m-%d %H:%M:%S'), deleted_record['id']))
            conn.commit()
            flash("ETF已恢复")
            conn.close()
            return redirect(url_for('etf.manage_etf'))

        cursor.execute("""
            INSERT INTO etf (etf_code, etf_name, tracking_index_code, level_1_industry,
                           level_2_industry, fund_company, establish_date, management_fee,
                           custody_fee, remark, create_time)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (etf_code, etf_name, tracking_index_code, level_1_industry,
              level_2_industry, fund_company, establish_date or None,
              management_fee, custody_fee, remark, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))

        conn.commit()
        flash("ETF添加成功")
    except Exception as e:
        conn.rollback()
        flash(f"添加失败：{str(e)}")
    finally:
        conn.close()

    return redirect(url_for('etf.manage_etf'))


@bp.route("/edit/<int:etf_id>", methods=['POST'])
@login_required
def edit_etf(etf_id):
    etf_code = request.form.get('etf_code', '').strip()
    etf_name = request.form.get('etf_name', '').strip()
    tracking_index_code = request.form.get('tracking_index_code', '').strip()
    level_1_industry = request.form.get('level_1_industry', '').strip()
    level_2_industry = request.form.get('level_2_industry', '').strip()
    fund_company = request.form.get('fund_company', '').strip()
    establish_date = request.form.get('establish_date', '').strip()
    management_fee = request.form.get('management_fee', '').strip()
    custody_fee = request.form.get('custody_fee', '').strip()
    remark = request.form.get('remark', '').strip()

    if not etf_code or not etf_name:
        flash("ETF代码和名称不能为空")
        return redirect(url_for('etf.manage_etf'))

    try:
        management_fee = float(management_fee) if management_fee else None
        custody_fee = float(custody_fee) if custody_fee else None
    except ValueError:
        flash("费用格式错误")
        return redirect(url_for('etf.manage_etf'))

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            UPDATE etf
            SET etf_code = ?, etf_name = ?, tracking_index_code = ?,
                level_1_industry = ?, level_2_industry = ?, fund_company = ?,
                establish_date = ?, management_fee = ?, custody_fee = ?,
                remark = ?, update_time = ?
            WHERE id = ?
        """, (etf_code, etf_name, tracking_index_code, level_1_industry,
              level_2_industry, fund_company, establish_date or None,
              management_fee, custody_fee, remark,
              datetime.now().strftime('%Y-%m-%d %H:%M:%S'), etf_id))

        conn.commit()
        flash("ETF更新成功")
    except Exception as e:
        conn.rollback()
        flash(f"更新失败：{str(e)}")
    finally:
        conn.close()

    return redirect(url_for('etf.manage_etf'))


@bp.route("/delete/<int:etf_id>", methods=['POST'])
@login_required
def delete_etf(etf_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            UPDATE etf
            SET is_del = 1, update_time = ?
            WHERE id = ?
        """, (datetime.now().strftime('%Y-%m-%d %H:%M:%S'), etf_id))

        conn.commit()
        flash("ETF删除成功")
    except Exception as e:
        conn.rollback()
        flash(f"删除失败：{str(e)}")
    finally:
        conn.close()

    return redirect(url_for('etf.manage_etf'))


@bp.route("/import", methods=['POST'])
@login_required
def import_etf():
    json_data = request.form.get('json_data', '').strip()

    if not json_data:
        flash("请输入JSON数据")
        return redirect(url_for('etf.manage_etf'))

    try:
        import json
        data_list = json.loads(json_data)

        if not isinstance(data_list, list):
            data_list = [data_list]

        conn = get_db_connection()
        cursor = conn.cursor()
        success_count = 0
        skip_count = 0

        for item in data_list:
            etf_code = item.get('etf_code', '').strip()
            etf_name = item.get('etf_name', '').strip()

            if not etf_code or not etf_name:
                skip_count += 1
                continue

            cursor.execute("SELECT id FROM etf WHERE etf_code = ? AND is_del = 0", (etf_code,))
            if cursor.fetchone():
                skip_count += 1
                continue

            cursor.execute("""
                INSERT INTO etf (etf_code, etf_name, tracking_index_code, level_1_industry,
                               level_2_industry, fund_company, establish_date, management_fee,
                               custody_fee, remark, create_time)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                etf_code,
                etf_name,
                item.get('tracking_index_code', '').strip() or None,
                item.get('level_1_industry', '').strip() or None,
                item.get('level_2_industry', '').strip() or None,
                item.get('fund_company', '').strip() or None,
                item.get('establish_date', '').strip() or None,
                item.get('management_fee'),
                item.get('custody_fee'),
                item.get('remark', '').strip() or None,
                datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            ))
            success_count += 1

        conn.commit()
        conn.close()

        if skip_count > 0:
            flash(f"成功导入 {success_count} 条，跳过 {skip_count} 条（已存在或数据不完整）")
        else:
            flash(f"成功导入 {success_count} 条")

    except json.JSONDecodeError:
        flash("JSON格式错误")
    except Exception as e:
        flash(f"导入失败：{str(e)}")

    return redirect(url_for('etf.manage_etf'))


@bp.route("/export")
@login_required
def export_etf():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT etf_code, etf_name, tracking_index_code, level_1_industry,
               level_2_industry, fund_company, establish_date, management_fee,
               custody_fee, remark
        FROM etf
        WHERE is_del = 0
        ORDER BY etf_code
    """)

    etfs = cursor.fetchall()
    conn.close()

    result = []
    for etf in etfs:
        result.append({
            'etf_code': etf['etf_code'],
            'etf_name': etf['etf_name'],
            'tracking_index_code': etf['tracking_index_code'],
            'level_1_industry': etf['level_1_industry'],
            'level_2_industry': etf['level_2_industry'],
            'fund_company': etf['fund_company'],
            'establish_date': etf['establish_date'],
            'management_fee': etf['management_fee'],
            'custody_fee': etf['custody_fee'],
            'remark': etf['remark']
        })

    return jsonify(result)


@bp.route("/daily")
@login_required
def manage_etf_daily():
    etf_id = request.args.get('etf_id', type=int)
    trade_date = request.args.get('trade_date', '')

    conn = get_db_connection()
    cursor = conn.cursor()

    if etf_id:
        cursor.execute("""
            SELECT d.*, e.etf_code, e.etf_name
            FROM etf_daily_metrics d
            JOIN etf e ON d.etf_id = e.id
            WHERE d.etf_id = ? AND d.is_del = 0
            ORDER BY d.trade_date DESC
            LIMIT 100
        """, (etf_id,))
    elif trade_date:
        cursor.execute("""
            SELECT d.*, e.etf_code, e.etf_name
            FROM etf_daily_metrics d
            JOIN etf e ON d.etf_id = e.id
            WHERE d.trade_date = ? AND d.is_del = 0
            ORDER BY e.etf_code
            LIMIT 100
        """, (trade_date,))
    else:
        cursor.execute("""
            SELECT d.*, e.etf_code, e.etf_name
            FROM etf_daily_metrics d
            JOIN etf e ON d.etf_id = e.id
            WHERE d.is_del = 0
            ORDER BY d.trade_date DESC, e.etf_code
            LIMIT 100
        """)

    metrics = cursor.fetchall()

    cursor.execute("SELECT id, etf_code, etf_name FROM etf WHERE is_del = 0 ORDER BY etf_code")
    etfs_for_select = cursor.fetchall()

    conn.close()

    return render_template("etf/daily.html", metrics=metrics, etf_id=etf_id, trade_date=trade_date, etfs_for_select=etfs_for_select)


@bp.route("/daily/add", methods=['POST'])
@login_required
def add_etf_daily():
    etf_id = request.form.get('etf_id', type=int)
    trade_date = request.form.get('trade_date', '').strip()

    if not etf_id or not trade_date:
        flash("ETF和日期不能为空")
        return redirect(url_for('etf.manage_etf_daily'))

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT id FROM etf_daily_metrics
            WHERE etf_id = ? AND trade_date = ? AND is_del = 0
        """, (etf_id, trade_date))
        if cursor.fetchone():
            flash("该ETF当日数据已存在")
            conn.close()
            return redirect(url_for('etf.manage_etf_daily', etf_id=etf_id))

        cursor.execute("""
            SELECT id FROM etf_daily_metrics
            WHERE etf_id = ? AND trade_date = ? AND is_del = 1
        """, (etf_id, trade_date))
        deleted_record = cursor.fetchone()
        if deleted_record:
            cursor.execute("""
                UPDATE etf_daily_metrics
                SET is_del = 0, open_price = ?, high_price = ?, low_price = ?,
                    close_price = ?, preclose_price = ?, volume = ?,
                    daily_change_percent = ?, trading_volume = ?, turnover_rate = ?,
                    adjustflag = ?, tradestatus = ?, ps_ttm = ?, pcf_ncf_ttm = ?, is_st = ?,
                    fund_scale = ?, iopv = ?, premium_discount_percent = ?,
                    ttm_pe = ?, pb_ratio = ?, pe_percentile_5y = ?,
                    dividend_yield = ?, avg_volume_20d = ?, return_1m = ?,
                    return_3m = ?, return_1y = ?, max_drawdown_1y = ?,
                    update_time = ?
                WHERE id = ?
            """, (
                request.form.get('open_price', '').strip() or None,
                request.form.get('high_price', '').strip() or None,
                request.form.get('low_price', '').strip() or None,
                request.form.get('close_price', '').strip() or None,
                request.form.get('preclose_price', '').strip() or None,
                request.form.get('volume', '').strip() or None,
                request.form.get('daily_change_percent', '').strip() or None,
                request.form.get('trading_volume', '').strip() or None,
                request.form.get('turnover_rate', '').strip() or None,
                request.form.get('adjustflag', '').strip() or None,
                request.form.get('tradestatus', '').strip() or None,
                request.form.get('ps_ttm', '').strip() or None,
                request.form.get('pcf_ncf_ttm', '').strip() or None,
                request.form.get('is_st', '').strip() or None,
                request.form.get('fund_scale', '').strip() or None,
                request.form.get('iopv', '').strip() or None,
                request.form.get('premium_discount_percent', '').strip() or None,
                request.form.get('ttm_pe', '').strip() or None,
                request.form.get('pb_ratio', '').strip() or None,
                request.form.get('pe_percentile_5y', '').strip() or None,
                request.form.get('dividend_yield', '').strip() or None,
                request.form.get('avg_volume_20d', '').strip() or None,
                request.form.get('return_1m', '').strip() or None,
                request.form.get('return_3m', '').strip() or None,
                request.form.get('return_1y', '').strip() or None,
                request.form.get('max_drawdown_1y', '').strip() or None,
                datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                deleted_record['id']
            ))
            conn.commit()
            flash("日频数据已恢复")
            conn.close()
            return redirect(url_for('etf.manage_etf_daily', etf_id=etf_id))

        cursor.execute("""
            INSERT INTO etf_daily_metrics
            (etf_id, trade_date, open_price, high_price, low_price,
             close_price, preclose_price, volume, daily_change_percent,
             trading_volume, turnover_rate, adjustflag, tradestatus, ps_ttm, pcf_ncf_ttm, is_st,
             fund_scale, iopv, premium_discount_percent,
             ttm_pe, pb_ratio, pe_percentile_5y,
             dividend_yield, avg_volume_20d, return_1m, return_3m,
             return_1y, max_drawdown_1y, create_time)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            etf_id,
            trade_date,
            request.form.get('open_price', '').strip() or None,
            request.form.get('high_price', '').strip() or None,
            request.form.get('low_price', '').strip() or None,
            request.form.get('close_price', '').strip() or None,
            request.form.get('preclose_price', '').strip() or None,
            request.form.get('volume', '').strip() or None,
            request.form.get('daily_change_percent', '').strip() or None,
            request.form.get('trading_volume', '').strip() or None,
            request.form.get('turnover_rate', '').strip() or None,
            request.form.get('adjustflag', '').strip() or None,
            request.form.get('tradestatus', '').strip() or None,
            request.form.get('ps_ttm', '').strip() or None,
            request.form.get('pcf_ncf_ttm', '').strip() or None,
            request.form.get('is_st', '').strip() or None,
            request.form.get('fund_scale', '').strip() or None,
            request.form.get('iopv', '').strip() or None,
            request.form.get('premium_discount_percent', '').strip() or None,
            request.form.get('ttm_pe', '').strip() or None,
            request.form.get('pb_ratio', '').strip() or None,
            request.form.get('pe_percentile_5y', '').strip() or None,
            request.form.get('dividend_yield', '').strip() or None,
            request.form.get('avg_volume_20d', '').strip() or None,
            request.form.get('return_1m', '').strip() or None,
            request.form.get('return_3m', '').strip() or None,
            request.form.get('return_1y', '').strip() or None,
            request.form.get('max_drawdown_1y', '').strip() or None,
            datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        ))

        conn.commit()
        flash("日频数据添加成功")
    except Exception as e:
        conn.rollback()
        flash(f"添加失败：{str(e)}")
    finally:
        conn.close()

    return redirect(url_for('etf.manage_etf_daily', etf_id=etf_id))


@bp.route("/daily/delete/<int:metric_id>", methods=['POST'])
@login_required
def delete_etf_daily(metric_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            UPDATE etf_daily_metrics
            SET is_del = 1
            WHERE id = ?
        """, (metric_id,))

        conn.commit()
        flash("数据删除成功")
    except Exception as e:
        conn.rollback()
        flash(f"删除失败：{str(e)}")
    finally:
        conn.close()

    return redirect(url_for('etf.manage_etf_daily'))


@bp.route("/daily/fetch", methods=['POST'])
@login_required
def fetch_daily_data():
    etf_id = request.form.get('etf_id', type=int)
    etf_code = request.form.get('etf_code', '').strip()
    start_date = request.form.get('start_date', '').strip()
    end_date = request.form.get('end_date', '').strip()

    if not etf_id:
        flash("ETF ID不能为空")
        return redirect(url_for('etf.manage_etf'))

    if not etf_code:
        flash("ETF代码不能为空")
        return redirect(url_for('etf.manage_etf'))

    if not start_date or not end_date:
        flash("请选择开始日期和结束日期")
        return redirect(url_for('etf.manage_etf'))

    baostock_code = etf_code
    if not (baostock_code.startswith('sh.') or baostock_code.startswith('sz.')):
        if len(etf_code) == 6:
            if etf_code.startswith('5'):
                baostock_code = 'sh.' + etf_code
            else:
                baostock_code = 'sz.' + etf_code

    try:
        import baostock as bs
        
        lg = bs.login()
        if lg.error_code != '0':
            flash(f"登录baostock失败: {lg.error_msg}")
            return redirect(url_for('etf.manage_etf'))

        rs = bs.query_history_k_data_plus(
            baostock_code,
            "date,code,open,high,low,close,preclose,volume,amount,turn,pctChg,peTTM,pbMRQ,psTTM,pcfNcfTTM",
            start_date=start_date,
            end_date=end_date,
            frequency="d"
        )

        if rs.error_code != '0':
            flash(f"查询数据失败: {rs.error_msg}")
            bs.logout()
            return redirect(url_for('etf.manage_etf'))

        conn = get_db_connection()
        cursor = conn.cursor()
        success_count = 0
        updated_count = 0

        while rs.next():
            row = rs.get_row_data()
            trade_date = row[0]
            open_price = float(row[2]) if row[2] else None
            high_price = float(row[3]) if row[3] else None
            low_price = float(row[4]) if row[4] else None
            close_price = float(row[5]) if row[5] else None
            preclose_price = float(row[6]) if row[6] else None
            volume = float(row[7]) if row[7] else None
            amount = float(row[8]) if row[8] else None
            turn = float(row[9]) if row[9] else None
            pct_chg = float(row[10]) if row[10] else None
            peTTM = float(row[11]) if row[11] else None
            pbMRQ = float(row[12]) if row[12] else None
            psTTM = float(row[13]) if row[13] else None
            pcfNcfTTM = float(row[14]) if row[14] else None

            cursor.execute("""
                SELECT id FROM etf_daily_metrics
                WHERE etf_id = ? AND trade_date = ?
            """, (etf_id, trade_date))
            existing_record = cursor.fetchone()

            if existing_record:
                cursor.execute("""
                    UPDATE etf_daily_metrics
                    SET open_price = ?, high_price = ?, low_price = ?,
                        close_price = ?, preclose_price = ?, volume = ?,
                        trading_volume = ?, turnover_rate = ?,
                        daily_change_percent = ?, ttm_pe = ?, pb_ratio = ?,
                        ps_ttm = ?, pcf_ncf_ttm = ?, update_time = ?
                    WHERE id = ?
                """, (open_price, high_price, low_price, close_price, preclose_price,
                      volume, amount, turn, pct_chg, peTTM, pbMRQ, psTTM, pcfNcfTTM,
                      datetime.now().strftime('%Y-%m-%d %H:%M:%S'), existing_record['id']))
                updated_count += 1
            else:
                cursor.execute("""
                    INSERT INTO etf_daily_metrics
                    (etf_id, trade_date, open_price, high_price, low_price,
                     close_price, preclose_price, volume, trading_volume,
                     turnover_rate, daily_change_percent, ttm_pe, pb_ratio,
                     ps_ttm, pcf_ncf_ttm, create_time)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (etf_id, trade_date, open_price, high_price, low_price,
                      close_price, preclose_price, volume, amount, turn,
                      pct_chg, peTTM, pbMRQ, psTTM, pcfNcfTTM,
                      datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
                success_count += 1

        conn.commit()
        conn.close()
        bs.logout()

        message = f"拉取完成！新增 {success_count} 条，更新 {updated_count} 条"
        flash(message)

    except ImportError:
        flash("未安装baostock库，请先安装: pip install baostock")
    except Exception as e:
        flash(f"拉取数据失败: {str(e)}")

    return redirect(url_for('etf.manage_etf'))


@bp.route("/daily/batch_fetch", methods=['POST'])
@login_required
def batch_fetch_daily_data():
    start_date = request.form.get('start_date', '').strip()
    end_date = request.form.get('end_date', '').strip()

    if not start_date or not end_date:
        flash("请选择开始日期和结束日期")
        return redirect(url_for('etf.manage_etf'))

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, etf_code FROM etf WHERE is_del = 0")
    etfs = cursor.fetchall()
    conn.close()

    if not etfs:
        flash("没有找到ETF数据")
        return redirect(url_for('etf.manage_etf'))

    total_success = 0
    total_updated = 0
    failed_etfs = []

    try:
        import baostock as bs
        
        lg = bs.login()
        if lg.error_code != '0':
            flash(f"登录baostock失败: {lg.error_msg}")
            return redirect(url_for('etf.manage_etf'))

        for etf in etfs:
            etf_id = etf['id']
            etf_code = etf['etf_code']

            baostock_code = etf_code
            if not (baostock_code.startswith('sh.') or baostock_code.startswith('sz.')):
                if len(etf_code) == 6:
                    if etf_code.startswith('5'):
                        baostock_code = 'sh.' + etf_code
                    else:
                        baostock_code = 'sz.' + etf_code

            rs = bs.query_history_k_data_plus(
                baostock_code,
                "date,code,open,high,low,close,preclose,volume,amount,turn,pctChg,peTTM,pbMRQ,psTTM,pcfNcfTTM",
                start_date=start_date,
                end_date=end_date,
                frequency="d"
            )

            if rs.error_code != '0':
                failed_etfs.append(etf_code)
                continue

            conn = get_db_connection()
            cursor = conn.cursor()
            etf_success = 0
            etf_updated = 0

            while rs.next():
                row = rs.get_row_data()
                trade_date = row[0]
                open_price = float(row[2]) if row[2] else None
                high_price = float(row[3]) if row[3] else None
                low_price = float(row[4]) if row[4] else None
                close_price = float(row[5]) if row[5] else None
                preclose_price = float(row[6]) if row[6] else None
                volume = float(row[7]) if row[7] else None
                amount = float(row[8]) if row[8] else None
                turn = float(row[9]) if row[9] else None
                pct_chg = float(row[10]) if row[10] else None
                peTTM = float(row[11]) if row[11] else None
                pbMRQ = float(row[12]) if row[12] else None
                psTTM = float(row[13]) if row[13] else None
                pcfNcfTTM = float(row[14]) if row[14] else None

                cursor.execute("""
                    SELECT id FROM etf_daily_metrics
                    WHERE etf_id = ? AND trade_date = ?
                """, (etf_id, trade_date))
                existing_record = cursor.fetchone()

                if existing_record:
                    cursor.execute("""
                        UPDATE etf_daily_metrics
                        SET open_price = ?, high_price = ?, low_price = ?,
                            close_price = ?, preclose_price = ?, volume = ?,
                            trading_volume = ?, turnover_rate = ?,
                            daily_change_percent = ?, ttm_pe = ?, pb_ratio = ?,
                            ps_ttm = ?, pcf_ncf_ttm = ?, update_time = ?
                        WHERE id = ?
                    """, (open_price, high_price, low_price, close_price, preclose_price,
                          volume, amount, turn, pct_chg, peTTM, pbMRQ, psTTM, pcfNcfTTM,
                          datetime.now().strftime('%Y-%m-%d %H:%M:%S'), existing_record['id']))
                    etf_updated += 1
                else:
                    cursor.execute("""
                        INSERT INTO etf_daily_metrics
                        (etf_id, trade_date, open_price, high_price, low_price,
                         close_price, preclose_price, volume, trading_volume,
                         turnover_rate, daily_change_percent, ttm_pe, pb_ratio,
                         ps_ttm, pcf_ncf_ttm, create_time)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (etf_id, trade_date, open_price, high_price, low_price,
                          close_price, preclose_price, volume, amount, turn,
                          pct_chg, peTTM, pbMRQ, psTTM, pcfNcfTTM,
                          datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
                    etf_success += 1

            conn.commit()
            conn.close()
            total_success += etf_success
            total_updated += etf_updated

        bs.logout()

        message = f"批量拉取完成！新增 {total_success} 条，更新 {total_updated} 条"
        if failed_etfs:
            message += f"。失败ETF: {', '.join(failed_etfs)}"
        flash(message)

    except ImportError:
        flash("未安装baostock库，请先安装: pip install baostock")
    except Exception as e:
        flash(f"批量拉取失败: {str(e)}")

    return redirect(url_for('etf.manage_etf'))
