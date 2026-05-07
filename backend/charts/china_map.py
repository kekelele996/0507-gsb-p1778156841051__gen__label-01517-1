#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""中国地图 - pyecharts"""

from pyecharts.charts import Map
from pyecharts import options as opts
from pyecharts.commons.utils import JsCode
from .base import (COLORS, BG_DARK, TEXT_COLOR, chart_html_wrapper)

# 省份简称 -> pyecharts v5 地图全称
PROVINCE_FULL_NAME = {
    '北京': '北京市', '天津': '天津市', '上海': '上海市', '重庆': '重庆市',
    '河北': '河北省', '山西': '山西省', '辽宁': '辽宁省', '吉林': '吉林省',
    '黑龙江': '黑龙江省', '江苏': '江苏省', '浙江': '浙江省', '安徽': '安徽省',
    '福建': '福建省', '江西': '江西省', '山东': '山东省', '河南': '河南省',
    '湖北': '湖北省', '湖南': '湖南省', '广东': '广东省', '海南': '海南省',
    '四川': '四川省', '贵州': '贵州省', '云南': '云南省', '陕西': '陕西省',
    '甘肃': '甘肃省', '青海': '青海省', '台湾': '台湾省',
    '内蒙古': '内蒙古自治区', '广西': '广西壮族自治区',
    '西藏': '西藏自治区', '宁夏': '宁夏回族自治区',
    '新疆': '新疆维吾尔自治区',
    '香港': '香港特别行政区', '澳门': '澳门特别行政区',
}


def create_china_map_chart(data: dict) -> str:
    map_pairs = []
    for item in data['map_data']:
        full_name = PROVINCE_FULL_NAME.get(item['name'], item['name'])
        map_pairs.append((full_name, item['value']))

    max_val = max((item['value'] for item in data['map_data']), default=100)

    chart = (
        Map(init_opts=opts.InitOpts(bg_color='transparent'))
        .add(
            '歌单数', map_pairs, maptype='china',
            is_roam=True, zoom=1.15,
            center=[105, 36],
            is_map_symbol_show=False,
            label_opts=opts.LabelOpts(is_show=False),
            itemstyle_opts=opts.ItemStyleOpts(
                area_color='#091a2e', border_color='#1a6a8a', border_width=1),
            emphasis_label_opts=opts.LabelOpts(
                is_show=True, color='#fff', font_size=10),
            emphasis_itemstyle_opts=opts.ItemStyleOpts(
                area_color=COLORS['secondary']),
        )
        .set_global_opts(
            tooltip_opts=opts.TooltipOpts(
                trigger='item', background_color=BG_DARK,
                border_color=COLORS['primary'],
                textstyle_opts=opts.TextStyleOpts(color='#fff', font_size=11),
                formatter=JsCode("""
                    function(params) {
                        return params.name + '<br/>歌单数: ' + (params.value || 0);
                    }
                """)),
            visualmap_opts=opts.VisualMapOpts(
                min_=0, max_=max_val,
                pos_left='2%', pos_top='5%',
                range_text=['高', '低'],
                textstyle_opts=opts.TextStyleOpts(color=TEXT_COLOR, font_size=8),
                item_width=8, item_height=40,
                is_calculable=False,
                range_color=['#0d4a6a', '#0d8ab0', '#00d4ff']),
            legend_opts=opts.LegendOpts(is_show=False),
        )
    )
    return chart_html_wrapper(chart.render_embed())
