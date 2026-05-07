#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pyecharts 图表公共配置
"""

# 主题色配置（与原前端一致）
COLORS = {
    'primary': '#00d4ff',
    'secondary': '#ffd700',
    'success': '#00ff88',
    'warning': '#ff9500',
    'danger': '#ff4757',
    'purple': '#a855f7',
    'pink': '#f472b6',
}

COLOR_GRADIENT = ['#00d4ff', '#00ff88', '#ffd700', '#ff9500', '#ff4757', '#a855f7']

# 通用背景色
BG_DARK = '#0d2137'
BG_CARD = '#0a1a2e'
BORDER_COLOR = '#1a5a7a'
SPLIT_LINE_COLOR = '#0e3348'
AXIS_LINE_COLOR = '#1a5a7a'
TEXT_COLOR = '#b0b8c0'
TEXT_MUTED = '#808890'


def format_number(num):
    """格式化大数字"""
    if num >= 100000000:
        return f'{num / 100000000:.1f}亿'
    elif num >= 10000:
        return f'{num / 10000:.1f}万'
    return f'{num:,}'


def chart_html_wrapper(chart_html: str) -> str:
    """
    包装图表 HTML，使 pyecharts 图表自适应 iframe 容器尺寸。
    关键：找到 echarts.init 生成的实例，resize 到 100% 宽高。
    """
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8">
<style>
html, body {{ margin: 0; padding: 0; width: 100%; height: 100%; overflow: hidden; background: transparent; }}
</style>
</head><body>
{chart_html}
<script>
(function() {{
    // pyecharts render_embed 会生成一个带固定宽高的 div + echarts.init
    // 找到所有 echarts 实例并 resize 到容器大小
    var containers = document.querySelectorAll('div[id]');
    containers.forEach(function(el) {{
        el.style.width = '100%';
        el.style.height = '100%';
    }});
    // 延迟 resize 确保 echarts 已初始化
    setTimeout(function() {{
        if (typeof echarts !== 'undefined') {{
            var doms = document.querySelectorAll('div[_echarts_instance_]');
            doms.forEach(function(dom) {{
                dom.style.width = '100%';
                dom.style.height = '100%';
                var instance = echarts.getInstanceByDom(dom);
                if (instance) instance.resize();
            }});
        }}
    }}, 50);
    // 监听 resize 事件
    window.addEventListener('resize', function() {{
        if (typeof echarts !== 'undefined') {{
            var doms = document.querySelectorAll('div[_echarts_instance_]');
            doms.forEach(function(dom) {{
                var instance = echarts.getInstanceByDom(dom);
                if (instance) instance.resize();
            }});
        }}
    }});
}})();
</script>
</body></html>"""
