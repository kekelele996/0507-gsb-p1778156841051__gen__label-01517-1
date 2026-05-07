#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""歌单创建时间分布折线图 - pyecharts"""

from pyecharts.charts import Line, Grid
from pyecharts import options as opts
from pyecharts.commons.utils import JsCode
from .base import (COLORS, BG_DARK, SPLIT_LINE_COLOR, AXIS_LINE_COLOR,
                   TEXT_COLOR, TEXT_MUTED, chart_html_wrapper)

Y_FORMATTER = JsCode("""
    function(value) {
        if (value >= 1e8) return (value/1e8).toFixed(0) + '亿';
        if (value >= 1e4) return (value/1e4).toFixed(0) + '万';
        return value;
    }
""")


def create_create_trend_chart(data: dict) -> str:
    """歌单创建时间分布折线图 - pyecharts"""
    line = (
        Line(init_opts=opts.InitOpts(bg_color='transparent'))
        .add_xaxis(data['months'])
        .add_yaxis(
            '创建数量', data['create_counts'],
            is_smooth=True, symbol='circle', symbol_size=6,
            label_opts=opts.LabelOpts(is_show=False),
            linestyle_opts=opts.LineStyleOpts(color=COLORS['purple'], width=2),
            itemstyle_opts=opts.ItemStyleOpts(color=COLORS['purple']),
            areastyle_opts=opts.AreaStyleOpts(
                color=JsCode("""
                    new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                        { offset: 0, color: 'rgba(168,85,247,0.35)' },
                        { offset: 0.7, color: 'rgba(168,85,247,0.08)' },
                        { offset: 1, color: 'rgba(168,85,247,0)' }
                    ])
                """)),
        )
        .set_global_opts(
            tooltip_opts=opts.TooltipOpts(
                trigger='axis', background_color=BG_DARK,
                border_color=COLORS['primary'],
                textstyle_opts=opts.TextStyleOpts(color='#fff', font_size=11),
                formatter=JsCode("""
                    function(params) {
                        var v = params[0].value;
                        if (v >= 1e8) v = (v/1e8).toFixed(1) + '亿';
                        else if (v >= 1e4) v = (v/1e4).toFixed(0) + '万';
                        else v = v.toLocaleString();
                        return params[0].name + '<br/>创建数量: ' + v;
                    }
                """)),
            xaxis_opts=opts.AxisOpts(
                boundary_gap=False,
                axisline_opts=opts.AxisLineOpts(
                    linestyle_opts=opts.LineStyleOpts(color=AXIS_LINE_COLOR)),
                axislabel_opts=opts.LabelOpts(color=TEXT_COLOR, font_size=9),
                axistick_opts=opts.AxisTickOpts(is_show=False)),
            yaxis_opts=opts.AxisOpts(
                split_number=5,
                min_=0,
                axisline_opts=opts.AxisLineOpts(is_show=False),
                axistick_opts=opts.AxisTickOpts(is_show=False),
                splitline_opts=opts.SplitLineOpts(
                    is_show=True,
                    linestyle_opts=opts.LineStyleOpts(color=SPLIT_LINE_COLOR)),
                axislabel_opts=opts.LabelOpts(
                    color=TEXT_MUTED, font_size=9, formatter=Y_FORMATTER)),
            legend_opts=opts.LegendOpts(is_show=False),
        )
    )
    grid = (
        Grid(init_opts=opts.InitOpts(bg_color='transparent'))
        .add(line, grid_opts=opts.GridOpts(
            pos_left='12%', pos_right='4%', pos_top='6%', pos_bottom='12%'))
    )
    return chart_html_wrapper(grid.render_embed())
