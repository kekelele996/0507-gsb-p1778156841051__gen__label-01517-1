#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
酷狗音乐歌单模拟数据生成器
基于真实数据分布特征生成模拟数据，用于补充爬取数据不足的情况。
"""

import csv
import os
import random
import math
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)

# 歌单类型及其权重（基于真实分布）
PLAYLIST_TYPES = {
    '流行': 25, '电子': 15, '轻音乐': 12, '民谣': 10, '国风': 9,
    '摇滚': 8, '嘻哈': 7, 'R&B': 5, '爵士': 5, '古典': 4,
}

# 语种分布
LANGUAGES = {
    '国语': 40, '英语': 25, '粤语': 15, '日语': 8, '韩语': 7, '其他': 5,
}

# 省份权重（模拟真实互联网用户分布）
PROVINCE_WEIGHTS = {
    '广东': 15, '浙江': 12, '江苏': 11, '北京': 10, '上海': 9,
    '四川': 8, '山东': 7, '河南': 6, '湖北': 5, '湖南': 5,
    '福建': 4, '安徽': 4, '河北': 3, '陕西': 3, '重庆': 3,
    '辽宁': 2, '江西': 2, '云南': 2, '广西': 2, '天津': 2,
    '黑龙江': 1, '吉林': 1, '山西': 1, '贵州': 1, '新疆': 1,
    '甘肃': 1, '内蒙古': 1, '海南': 1, '宁夏': 0.5, '青海': 0.5,
    '西藏': 0.3, '香港': 0.5, '澳门': 0.2, '台湾': 0.5,
}

# 年份权重（2013-2025，越近的年份数据越多）
YEAR_WEIGHTS = {
    2013: 1, 2014: 1, 2015: 2, 2016: 2, 2017: 3,
    2018: 5, 2019: 7, 2020: 10, 2021: 12, 2022: 14,
    2023: 18, 2024: 22, 2025: 20,
}

# 合法年份范围
VALID_YEAR_MIN = 2013
VALID_YEAR_MAX = 2025

# 歌单名称模板库（按类型分组）
NAME_TEMPLATES = {
    '流行': [
        '华语流行金曲精选{n}', '最新流行热歌榜{n}', '热门华语歌曲合集{n}',
        '年度流行金曲TOP{n}', '华语乐坛经典回顾{n}', '新歌速递｜流行前线{n}',
        '百听不厌的华语经典{n}', '流行音乐私藏歌单{n}', '华语流行必听{n}首',
        '每日推荐流行好歌{n}', '热歌排行榜精选{n}', '华语金曲{n}首珍藏',
        '流行音乐年度盘点{n}', '最火华语歌曲{n}首', '经典流行老歌回忆{n}',
        '网络热门流行歌曲{n}', '华语新歌推荐{n}', '流行音乐发烧友{n}',
    ],
    '摇滚': [
        '经典摇滚不死{n}', '摇滚精神永存{n}', '华语摇滚黄金年代{n}',
        '欧美摇滚经典{n}', '独立摇滚精选{n}', '朋克摇滚合集{n}',
        '摇滚乐队现场{n}', '另类摇滚之声{n}', '金属摇滚重磅{n}',
        '后摇滚氛围音乐{n}', '英伦摇滚精选{n}', '车库摇滚合集{n}',
    ],
    '民谣': [
        '民谣时光｜温暖你的耳朵{n}', '校园民谣青春记忆{n}', '独立民谣精选{n}',
        '吉他弹唱民谣集{n}', '文艺民谣小清新{n}', '民谣歌手私藏{n}',
        '安静的民谣时光{n}', '旅行路上的民谣{n}', '深夜民谣电台{n}',
        '青春校园民谣{n}', '治愈系民谣合集{n}', '民谣弹唱精选{n}',
    ],
    '电子': [
        'DJ嗨曲精选{n}', '电音派对合集{n}', 'EDM舞曲精选{n}',
        '夜店电音嗨曲{n}', '蹦迪必备电子{n}', '电子音乐前沿{n}',
        'House音乐精选{n}', 'Trance电子之旅{n}', '电音节精选{n}',
        '车载DJ劲爆舞曲{n}', '电子音乐合集{n}', '深夜电音派对{n}',
    ],
    '古典': [
        '古典音乐入门{n}', '钢琴曲精选{n}', '交响乐经典{n}',
        '小提琴名曲{n}', '古典音乐放松{n}', '巴赫莫扎特精选{n}',
        '大提琴深情演绎{n}', '古典器乐合集{n}', '古典音乐助眠{n}',
        '世界名曲欣赏{n}', '古典钢琴独奏{n}', '室内乐精选{n}',
    ],
    'R&B': [
        'R&B节奏布鲁斯{n}', '灵魂乐精选{n}', 'Soul音乐合集{n}',
        '节奏蓝调经典{n}', 'R&B慢歌精选{n}', '欧美R&B热歌{n}',
        '华语R&B精选{n}', '深夜R&B电台{n}', '节奏感十足{n}',
        'Neo-Soul新灵魂{n}', 'R&B情歌合集{n}', '布鲁斯之夜{n}',
    ],
    '嘻哈': [
        '中文说唱精选{n}', 'Hip-Hop嘻哈合集{n}', 'Rap说唱热歌{n}',
        '嘻哈音乐前线{n}', '地下说唱精选{n}', '欧美嘻哈经典{n}',
        '华语说唱新势力{n}', '嘻哈Freestyle{n}', 'Trap音乐合集{n}',
        '说唱巅峰对决{n}', '嘻哈文化精选{n}', '中国新说唱{n}',
    ],
    '爵士': [
        '爵士乐经典{n}', 'Jazz咖啡时光{n}', '爵士蓝调之夜{n}',
        '经典爵士名曲{n}', '爵士钢琴精选{n}', '现代爵士合集{n}',
        '爵士乐入门{n}', 'Smooth Jazz{n}', '爵士萨克斯{n}',
        '午后爵士时光{n}', '爵士酒吧音乐{n}', '自由爵士探索{n}',
    ],
    '轻音乐': [
        '轻音乐放松减压{n}', '纯音乐助眠{n}', 'BGM背景音乐{n}',
        '安静学习纯音乐{n}', '冥想放松音乐{n}', '自然白噪音{n}',
        '钢琴轻音乐{n}', '睡前助眠音乐{n}', '工作学习BGM{n}',
        '瑜伽冥想音乐{n}', '大自然的声音{n}', '放松减压纯音乐{n}',
    ],
    '国风': [
        '国风古韵精选{n}', '古风仙侠音乐{n}', '中国风经典{n}',
        '古风歌曲合集{n}', '国风新潮音乐{n}', '汉服古风BGM{n}',
        '戏腔国风精选{n}', '古风填词佳作{n}', '仙侠游戏音乐{n}',
        '传统民乐精选{n}', '国风电子融合{n}', '古风二次元{n}',
    ],
}


def weighted_choice(choices_weights: dict):
    """按权重随机选择"""
    items = list(choices_weights.keys())
    weights = list(choices_weights.values())
    return random.choices(items, weights=weights, k=1)[0]


def generate_play_count(playlist_type: str, year: int) -> int:
    """生成播放量（符合幂律分布）"""
    # 基础播放量范围
    base = random.lognormvariate(mu=10, sigma=1.5)
    base = max(1000, min(int(base), 5000000))
    # 流行类型播放量更高
    type_multiplier = {'流行': 1.5, '电子': 1.3, '嘻哈': 1.2}.get(playlist_type, 1.0)
    # 近年数据播放量更高
    year_multiplier = 0.3 + (year - VALID_YEAR_MIN) * 0.06
    return int(base * type_multiplier * year_multiplier)


def generate_playlist_name(playlist_type: str, index: int) -> str:
    """生成歌单名称"""
    templates = NAME_TEMPLATES.get(playlist_type, NAME_TEMPLATES['流行'])
    template = random.choice(templates)
    n = random.choice([50, 100, 150, 200, 300, 500, index % 999 + 1])
    return template.format(n=n)


def generate_records(start_id: int, count: int) -> List[Dict]:
    """
    生成指定数量的模拟歌单数据

    Args:
        start_id: 起始ID
        count: 生成数量

    Returns:
        歌单数据列表
    """
    records = []
    for i in range(count):
        playlist_type = weighted_choice(PLAYLIST_TYPES)
        year = weighted_choice(YEAR_WEIGHTS)
        month = random.randint(1, 12)
        play_count = generate_play_count(playlist_type, year)

        # 其他指标基于播放量按比例生成
        share_count = int(play_count * random.uniform(0.005, 0.08))
        comment_count = int(play_count * random.uniform(0.002, 0.04))
        collect_count = int(play_count * random.uniform(0.02, 0.15))
        song_count = random.choices(
            [random.randint(10, 50), random.randint(51, 100),
             random.randint(101, 200), random.randint(201, 500)],
            weights=[35, 30, 25, 10], k=1
        )[0]

        record = {
            'id': start_id + i,
            'name': generate_playlist_name(playlist_type, i),
            'type': playlist_type,
            'play_count': play_count,
            'share_count': share_count,
            'comment_count': comment_count,
            'collect_count': collect_count,
            'song_count': song_count,
            'language': weighted_choice(LANGUAGES),
            'creator_gender': random.choices(['男', '女'], weights=[55, 45])[0],
            'province': weighted_choice(PROVINCE_WEIGHTS),
            'create_year': year,
            'create_month': month,
        }
        records.append(record)
    return records


def ensure_data(target_count: int = 10000, filepath: str = None) -> str:
    """
    确保数据文件达到目标数量。
    如果已有数据不足，则补充模拟数据至目标数量。

    Args:
        target_count: 目标数据量
        filepath: CSV文件路径，默认为同目录下的 playlist_data.csv

    Returns:
        CSV文件路径
    """
    if filepath is None:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        filepath = os.path.join(script_dir, 'playlist_data.csv')

    fieldnames = [
        'id', 'name', 'type', 'play_count', 'share_count',
        'comment_count', 'collect_count', 'song_count',
        'language', 'creator_gender', 'province',
        'create_year', 'create_month'
    ]

    existing_rows = []
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            existing_rows = list(reader)
        logger.info("已有数据: %d 条", len(existing_rows))

    # 过滤掉超出合法年份范围（2013-2025）的数据
    before_filter = len(existing_rows)
    existing_rows = [
        row for row in existing_rows
        if VALID_YEAR_MIN <= int(float(row.get('create_year', 0))) <= VALID_YEAR_MAX
    ]
    filtered_count = before_filter - len(existing_rows)
    if filtered_count > 0:
        logger.info("已过滤 %d 条超出年份范围(%d-%d)的数据", filtered_count, VALID_YEAR_MIN, VALID_YEAR_MAX)

    if len(existing_rows) >= target_count:
        logger.info("数据量已达标 (%d >= %d)，无需补充", len(existing_rows), target_count)
        return filepath

    need_count = target_count - len(existing_rows)
    start_id = len(existing_rows) + 1
    logger.info("需要补充 %d 条数据 (当前 %d, 目标 %d)", need_count, len(existing_rows), target_count)

    new_records = generate_records(start_id, need_count)

    # 写入文件：保留已有数据 + 追加新数据
    with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        # 写回已有数据
        for row in existing_rows:
            # 确保字段类型正确
            for int_field in ['id', 'play_count', 'share_count', 'comment_count',
                              'collect_count', 'song_count', 'create_year', 'create_month']:
                if int_field in row:
                    row[int_field] = int(float(row[int_field])) if row[int_field] else 0
            writer.writerow(row)
        # 写入新数据
        writer.writerows(new_records)

    total = len(existing_rows) + len(new_records)
    logger.info("数据补充完成，共 %d 条数据已保存到: %s", total, filepath)
    return filepath


def main(target_count: int = 10000):
    """主函数：独立运行时生成完整数据集"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    logger.info("=" * 60)
    logger.info("酷狗音乐歌单模拟数据生成器")
    logger.info("=" * 60)
    ensure_data(target_count)


if __name__ == '__main__':
    main(10000)
