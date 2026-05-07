#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
酷狗音乐数据分析 Flask API 服务
基于 pyecharts 生成可视化图表
"""

from flask import Flask, jsonify, request, Response
from flask_cors import CORS
import pandas as pd
import os
import logging
from functools import wraps
import traceback

from charts import (
    create_type_ranking_chart,
    create_monthly_trend_chart,
    create_song_count_chart,
    create_china_map_chart,
    create_top5_chart,
    create_collect_trend_chart,
    create_language_chart,
    create_create_time_distribution_chart,
)

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# 数据文件路径
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
DATA_FILE = os.path.join(DATA_DIR, 'playlist_data.csv')

# 全局数据缓存
_data_cache = None

# 参数校验常量
VALID_YEAR_MIN = 2013
VALID_YEAR_MAX = 2025


class ValidationError(Exception):
    """参数校验错误"""
    pass


def validate_year(year, allow_none=True):
    """
    校验年份参数

    Args:
        year: 年份值
        allow_none: 是否允许为空

    Returns:
        校验后的年份值（int 或 None）

    Raises:
        ValidationError: 年份不在合法范围内
    """
    if year is None:
        if allow_none:
            return None
        raise ValidationError("年份参数不能为空")

    try:
        year = int(year)
    except (ValueError, TypeError):
        raise ValidationError(f"年份参数必须是整数，收到: {year}")

    if year < VALID_YEAR_MIN or year > VALID_YEAR_MAX:
        raise ValidationError(f"年份必须在 {VALID_YEAR_MIN}-{VALID_YEAR_MAX} 范围内，收到: {year}")

    return year


def ensure_sufficient_data(target_count: int = 10000):
    """确保数据量达标，不足则用模拟数据补齐"""
    try:
        from data.generate_data import ensure_data
        ensure_data(target_count=target_count, filepath=DATA_FILE)
    except Exception as e:
        logger.error(f"数据补充失败: {e}")


def run_crawler(target_count: int = 10000):
    """执行爬虫获取最新数据"""
    try:
        from data.crawler import KugouCrawler, save_to_csv
        logger.info(f"开始执行爬虫，目标数据量: {target_count}")
        crawler = KugouCrawler(delay_range=(0.5, 1.5))
        data = crawler.crawl(target_count=target_count)
        if data:
            save_to_csv(data)
            logger.info(f"爬虫完成，共获取 {len(data)} 条数据")
            return True
        else:
            logger.warning("爬虫未获取到数据")
            return False
    except Exception as e:
        logger.error(f"爬虫执行失败: {e}")
        return False


def get_data():
    """获取数据（带缓存），过滤掉超出2013-2025年份范围的数据"""
    global _data_cache
    if _data_cache is None:
        if not os.path.exists(DATA_FILE):
            logger.warning("数据文件不存在，生成模拟数据...")
            ensure_sufficient_data(10000)
        _data_cache = pd.read_csv(DATA_FILE)
        # 过滤掉超出合法年份范围的数据
        before_count = len(_data_cache)
        _data_cache = _data_cache[
            (_data_cache['create_year'] >= 2013) & (_data_cache['create_year'] <= 2025)
        ].copy()
        filtered = before_count - len(_data_cache)
        if filtered > 0:
            logger.info(f"已过滤 {filtered} 条超出年份范围(2013-2025)的数据")
        # 如果数据不足1万条，补充数据
        if len(_data_cache) < 10000:
            logger.warning(f"数据量不足 ({len(_data_cache)} 条)，补充至1万条...")
            ensure_sufficient_data(10000)
            _data_cache = pd.read_csv(DATA_FILE)
            _data_cache = _data_cache[
                (_data_cache['create_year'] >= 2013) & (_data_cache['create_year'] <= 2025)
            ].copy()
        logger.info(f"数据加载完成，共 {len(_data_cache)} 条记录")
    return _data_cache


def api_response(func):
    """API响应装饰器，统一处理异常和响应格式"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            result = func(*args, **kwargs)
            return jsonify({
                'code': 200,
                'message': 'success',
                'data': result
            })
        except ValidationError as e:
            logger.warning(f"参数校验失败: {str(e)}")
            return jsonify({
                'code': 400,
                'message': str(e),
                'data': None
            }), 400
        except Exception as e:
            logger.error(f"API Error: {str(e)}\n{traceback.format_exc()}")
            return jsonify({
                'code': 500,
                'message': str(e),
                'data': None
            }), 500
    return wrapper


def chart_response(func):
    """图表HTML响应装饰器"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            html = func(*args, **kwargs)
            return Response(html, mimetype='text/html; charset=utf-8')
        except ValidationError as e:
            logger.warning(f"参数校验失败: {str(e)}")
            return Response(
                f'<html><body style="color:#ff9f43;background:transparent;display:flex;'
                f'align-items:center;justify-content:center;height:100%;margin:0;">'
                f'<p>参数错误: {str(e)}</p></body></html>',
                mimetype='text/html; charset=utf-8',
                status=400,
            )
        except Exception as e:
            logger.error(f"Chart Error: {str(e)}\n{traceback.format_exc()}")
            return Response(
                f'<html><body style="color:#ff4757;background:transparent;display:flex;'
                f'align-items:center;justify-content:center;height:100%;margin:0;">'
                f'<p>图表加载失败: {str(e)}</p></body></html>',
                mimetype='text/html; charset=utf-8',
                status=500,
            )
    return wrapper


# ==================== 数据 JSON 接口（保留原有） ====================

@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    return jsonify({'status': 'ok', 'message': '服务运行正常'})


@app.route('/api/playlist/core-stats', methods=['GET'])
@api_response
def get_core_stats():
    """获取核心数据指标"""
    logger.info("请求: 核心数据指标")
    df = get_data()
    df_2025 = df[df['create_year'] == 2025]
    male_count = len(df_2025[df_2025['creator_gender'] == '男'])
    female_count = len(df_2025[df_2025['creator_gender'] == '女'])
    total_playlists = len(df)
    total_plays = int(df['play_count'].sum())
    total_collects = int(df['collect_count'].sum())
    return {
        'male_count': male_count,
        'female_count': female_count,
        'total_playlists': total_playlists,
        'total_plays': total_plays,
        'total_collects': total_collects,
        'year': 2025
    }


@app.route('/api/playlist/province-list', methods=['GET'])
@api_response
def get_province_list():
    """获取省份列表数据（供前端渲染列表）"""
    year = validate_year(request.args.get('year', type=int))
    df = get_data()
    if year:
        df = df[df['create_year'] == year]
    province_stats = df.groupby('province').size().reset_index(name='count')
    province_stats = province_stats.sort_values('count', ascending=False)
    return {
        'province_list': province_stats.head(10).to_dict('records'),
        'total': len(df),
        'year': year
    }


@app.route('/api/playlist/years', methods=['GET'])
@api_response
def get_available_years():
    """获取可用年份列表"""
    logger.info("请求: 可用年份列表")
    df = get_data()
    years = sorted(df['create_year'].unique().tolist())
    return {'years': years}


# ==================== pyecharts 图表 HTML 接口 ====================

@app.route('/api/chart/type-ranking', methods=['GET'])
@chart_response
def chart_type_ranking():
    """pyecharts: 歌单类型排行柱状图"""
    logger.info("请求: pyecharts 歌单类型排行")
    df = get_data()
    type_stats = df.groupby('type').agg({
        'play_count': 'sum', 'id': 'count'
    }).reset_index()
    type_stats.columns = ['type', 'total_play', 'count']
    type_stats = type_stats.sort_values('total_play', ascending=False)
    data = {
        'types': type_stats['type'].tolist(),
        'play_counts': type_stats['total_play'].tolist(),
    }
    return create_type_ranking_chart(data)


@app.route('/api/chart/monthly-trend', methods=['GET'])
@chart_response
def chart_monthly_trend():
    """pyecharts: 月度趋势折线图"""
    logger.info("请求: pyecharts 月度趋势")
    df = get_data()
    monthly_stats = df.groupby('create_month').agg({
        'share_count': 'sum', 'comment_count': 'sum'
    }).reset_index()
    monthly_stats = monthly_stats.sort_values('create_month')
    data = {
        'months': [f'{m}月' for m in monthly_stats['create_month'].tolist()],
        'share_counts': monthly_stats['share_count'].tolist(),
        'comment_counts': monthly_stats['comment_count'].tolist(),
    }
    return create_monthly_trend_chart(data)


@app.route('/api/chart/song-count', methods=['GET'])
@chart_response
def chart_song_count():
    """pyecharts: 歌曲数量分布环形图"""
    logger.info("请求: pyecharts 歌曲数量分布")
    df = get_data()
    bins = [0, 50, 100, 150, 300, 500, float('inf')]
    labels = ['0-50首', '51-100首', '101-150首', '151-300首', '301-500首', '500首以上']
    df_copy = df.copy()
    df_copy['song_range'] = pd.cut(df_copy['song_count'], bins=bins, labels=labels, right=True)
    dist = df_copy['song_range'].value_counts().sort_index()
    data = {
        'ranges': dist.index.tolist(),
        'counts': dist.values.tolist(),
    }
    return create_song_count_chart(data)


@app.route('/api/chart/china-map', methods=['GET'])
@chart_response
def chart_china_map():
    """pyecharts: 中国地图"""
    year = validate_year(request.args.get('year', type=int))
    logger.info(f"请求: pyecharts 中国地图, 年份: {year}")
    df = get_data()
    if year:
        df = df[df['create_year'] == year]
    province_stats = df.groupby('province').size().reset_index(name='count')
    province_stats = province_stats.sort_values('count', ascending=False)
    map_data = [
        {'name': row['province'], 'value': row['count']}
        for _, row in province_stats.iterrows()
    ]
    data = {'map_data': map_data}
    return create_china_map_chart(data)


@app.route('/api/chart/top5', methods=['GET'])
@chart_response
def chart_top5():
    """pyecharts: TOP5横向条形图"""
    logger.info("请求: pyecharts TOP5")
    df = get_data()
    top5 = df.nlargest(5, 'play_count')[['name', 'play_count', 'type']]
    data = {
        'names': top5['name'].tolist(),
        'play_counts': top5['play_count'].tolist(),
    }
    return create_top5_chart(data)


@app.route('/api/chart/collect-trend', methods=['GET'])
@chart_response
def chart_collect_trend():
    """pyecharts: 收藏量趋势折线图"""
    logger.info("请求: pyecharts 收藏量趋势")
    df = get_data()
    monthly_collect = df.groupby('create_month')['collect_count'].sum().reset_index()
    monthly_collect = monthly_collect.sort_values('create_month')
    data = {
        'months': [f'{m}月' for m in monthly_collect['create_month'].tolist()],
        'collect_counts': monthly_collect['collect_count'].tolist(),
    }
    return create_collect_trend_chart(data)


@app.route('/api/chart/language', methods=['GET'])
@chart_response
def chart_language():
    """pyecharts: 语种分布饼图"""
    logger.info("请求: pyecharts 语种分布")
    df = get_data()
    lang_stats = df.groupby('language')['play_count'].sum().reset_index()
    lang_stats = lang_stats.sort_values('play_count', ascending=False)
    data = {
        'languages': lang_stats['language'].tolist(),
        'play_counts': lang_stats['play_count'].tolist(),
    }
    return create_language_chart(data)


@app.route('/api/chart/create-time-distribution', methods=['GET'])
@chart_response
def chart_create_time_distribution() -> str:
    """pyecharts: 歌单创建时间分布折线图"""
    logger.info("请求: pyecharts 歌单创建时间分布")
    df = get_data()
    monthly_create = df.groupby(['create_year', 'create_month']).size().reset_index(name='count')
    monthly_create = monthly_create.sort_values(['create_year', 'create_month'])
    monthly_create['label'] = monthly_create.apply(
        lambda r: f"{int(r['create_year'])}年{int(r['create_month'])}月", axis=1)
    data = {
        'months': monthly_create['label'].tolist(),
        'counts': monthly_create['count'].tolist(),
    }
    return create_create_time_distribution_chart(data)


# 全局异常处理
@app.errorhandler(404)
def not_found(error):
    return jsonify({'code': 404, 'message': '接口不存在', 'data': None}), 404


@app.errorhandler(500)
def internal_error(error):
    logger.error(f"服务器内部错误: {str(error)}")
    return jsonify({'code': 500, 'message': '服务器内部错误', 'data': None}), 500


if __name__ == '__main__':
    force_crawl = os.environ.get('FORCE_CRAWL', 'false').lower() == 'true'
    if force_crawl:
        logger.info("检测到 FORCE_CRAWL=true，强制执行爬虫...")
        run_crawler(10000)
    logger.info("正在预加载数据...")
    get_data()
    logger.info("数据预加载完成，启动服务...")
    app.run(host='0.0.0.0', port=9999, debug=False)
