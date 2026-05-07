#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""月度分享量和评论数趋势折线图 - pyecharts"""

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


def create_monthly_trend_chart(data: dict) -> str:
    line = (
        Line(init_opts=opts.InitOpts(bg_color='transparent'))
        .add_xaxis(data['months'])
        .add_yaxis(
            '分享量', data['share_counts'],
            is_smooth=True, symbol='circle', symbol_size=6,
            label_opts=opts.LabelOpts(is_show=False),
            linestyle_opts=opts.LineStyleOpts(color=COLORS['primary'], width=2),
            itemstyle_opts=opts.ItemStyleOpts(color=COLORS['primary']),
            areastyle_opts=opts.AreaStyleOpts(
                color=JsCode("""
                    new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                        { offset: 0, color: 'rgba(0,212,255,0.3)' },
                        { offset: 0.7, color: 'rgba(0,212,255,0.05)' },
                        { offset: 1, color: 'rgba(0,212,255,0)' }
                    ])
                """)),
        )
        .add_yaxis(
            '评论数', data['comment_counts'],
            is_smooth=True, symbol='circle', symbol_size=6,
            label_opts=opts.LabelOpts(is_show=False),
            linestyle_opts=opts.LineStyleOpts(color=COLORS['secondary'], width=2),
            itemstyle_opts=opts.ItemStyleOpts(color=COLORS['secondary']),
            areastyle_opts=opts.AreaStyleOpts(
                color=JsCode("""
                    new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                        { offset: 0, color: 'rgba(255,215,0,0.2)' },
                        { offset: 0.7, color: 'rgba(255,215,0,0.03)' },
                        { offset: 1, color: 'rgba(255,215,0,0)' }
                    ])
                """)),
        )
        .set_global_opts(
            tooltip_opts=opts.TooltipOpts(
                trigger='axis', background_color=BG_DARK,
                border_color=COLORS['primary'],
                textstyle_opts=opts.TextStyleOpts(color='#fff', font_size=11)),
            legend_opts=opts.LegendOpts(
                pos_top='2%', pos_right='5%',
                textstyle_opts=opts.TextStyleOpts(color=TEXT_COLOR, font_size=9),
                item_width=12, item_height=8),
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
        )
    )
    grid = (
        Grid(init_opts=opts.InitOpts(bg_color='transparent'))
        .add(line, grid_opts=opts.GridOpts(
            pos_left='12%', pos_right='4%', pos_top='18%', pos_bottom='12%'))
    )
    return chart_html_wrapper(grid.render_embed())
