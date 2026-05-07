#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""歌曲数量分布环形图 - pyecharts"""

from pyecharts.charts import Pie
from pyecharts import options as opts
from .base import (COLORS, BG_DARK, COLOR_GRADIENT, TEXT_COLOR,
                   chart_html_wrapper)


def create_song_count_chart(data: dict) -> str:
    pie_data = list(zip(data['ranges'], data['counts']))

    chart = (
        Pie(init_opts=opts.InitOpts(bg_color='transparent'))
        .add(
            '', pie_data,
            radius=['35%', '60%'],
            center=['38%', '50%'],
            label_opts=opts.LabelOpts(is_show=False),
            itemstyle_opts=opts.ItemStyleOpts(
                border_radius=4, border_color=BG_DARK, border_width=2),
        )
        .set_colors(COLOR_GRADIENT)
        .set_global_opts(
            tooltip_opts=opts.TooltipOpts(
                trigger='item', background_color=BG_DARK,
                border_color=COLORS['primary'],
                textstyle_opts=opts.TextStyleOpts(color='#fff', font_size=11),
                formatter='{b}: {c} ({d}%)'),
            legend_opts=opts.LegendOpts(
                orient='vertical', pos_right='3%', pos_top='center',
                textstyle_opts=opts.TextStyleOpts(color=TEXT_COLOR, font_size=9),
                item_width=10, item_height=8, item_gap=8),
        )
    )
    return chart_html_wrapper(chart.render_embed())
