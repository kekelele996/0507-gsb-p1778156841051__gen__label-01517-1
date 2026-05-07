#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TOP5横向条形图 - pyecharts"""

from pyecharts.charts import Bar, Grid
from pyecharts import options as opts
from pyecharts.commons.utils import JsCode
from .base import (COLORS, BG_DARK, SPLIT_LINE_COLOR, AXIS_LINE_COLOR,
                   TEXT_COLOR, TEXT_MUTED, chart_html_wrapper)

VAL_FORMATTER = JsCode("""
    function(params) {
        var v = params.value;
        if (v >= 1e8) return (v/1e8).toFixed(1) + '亿';
        if (v >= 1e4) return (v/1e4).toFixed(0) + '万';
        return v.toLocaleString();
    }
""")

X_FORMATTER = JsCode("""
    function(value) {
        if (value >= 1e8) return (value/1e8).toFixed(1) + '亿';
        if (value >= 1e4) return (value/1e4).toFixed(0) + '万';
        return value;
    }
""")


def create_top5_chart(data: dict) -> str:
    names = list(reversed(data['names']))
    values = list(reversed(data['play_counts']))
    short_names = [n[:8] + '..' if len(n) > 8 else n for n in names]

    bar = (
        Bar(init_opts=opts.InitOpts(bg_color='transparent'))
        .add_xaxis(short_names)
        .add_yaxis(
            '', values, bar_width='45%',
            label_opts=opts.LabelOpts(
                is_show=True, position='right',
                color=COLORS['secondary'], font_size=9,
                formatter=VAL_FORMATTER),
            itemstyle_opts=opts.ItemStyleOpts(
                border_radius=[0, 3, 3, 0],
                color=JsCode("""
                    new echarts.graphic.LinearGradient(0, 0, 1, 0, [
                        { offset: 0, color: '#4d4000' },
                        { offset: 1, color: '#ffd700' }
                    ])
                """)),
        )
        .reversal_axis()
        .set_global_opts(
            tooltip_opts=opts.TooltipOpts(
                trigger='axis', axis_pointer_type='shadow',
                background_color=BG_DARK, border_color=COLORS['primary'],
                textstyle_opts=opts.TextStyleOpts(color='#fff', font_size=11),
                formatter=JsCode("""
                    function(params) {
                        var v = params[0].value;
                        if (v >= 1e8) v = (v/1e8).toFixed(1) + '亿';
                        else if (v >= 1e4) v = (v/1e4).toFixed(0) + '万';
                        else v = v.toLocaleString();
                        return params[0].name + '<br/>播放量: ' + v;
                    }
                """)),
            xaxis_opts=opts.AxisOpts(
                split_number=3,
                axisline_opts=opts.AxisLineOpts(is_show=False),
                axistick_opts=opts.AxisTickOpts(is_show=False),
                splitline_opts=opts.SplitLineOpts(
                    is_show=True,
                    linestyle_opts=opts.LineStyleOpts(color=SPLIT_LINE_COLOR)),
                axislabel_opts=opts.LabelOpts(
                    color=TEXT_MUTED, font_size=9, formatter=X_FORMATTER)),
            yaxis_opts=opts.AxisOpts(
                axisline_opts=opts.AxisLineOpts(
                    linestyle_opts=opts.LineStyleOpts(color=AXIS_LINE_COLOR)),
                axistick_opts=opts.AxisTickOpts(is_show=False),
                axislabel_opts=opts.LabelOpts(
                    color=TEXT_COLOR, font_size=9, margin=6)),
            legend_opts=opts.LegendOpts(is_show=False),
        )
    )
    grid = (
        Grid(init_opts=opts.InitOpts(bg_color='transparent'))
        .add(bar, grid_opts=opts.GridOpts(
            pos_left='22%', pos_right='16%', pos_top='5%', pos_bottom='8%'))
    )
    return chart_html_wrapper(grid.render_embed())
