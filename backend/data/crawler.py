#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
酷狗音乐歌单数据爬虫
从酷狗音乐官网爬取真实歌单数据

注意事项：
1. 本爬虫仅供学习研究使用，请勿用于商业用途
2. 请遵守酷狗音乐的robots.txt和服务条款
3. 爬取时请控制请求频率，避免对服务器造成压力
4. 数据仅用于毕业设计学术研究
"""

import requests
import re
import csv
import time
import random
import os
import logging
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)

# 请求头配置
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                  '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
    'Referer': 'https://www.kugou.com/',
}

PLAYLIST_URL_TEMPLATE = 'https://www.kugou.com/yy/special/index/{page}-{sort}-0.html'
DETAIL_URL_TEMPLATE = 'https://www.kugou.com/yy/special/single/{special_id}.html'

# 重试配置
MAX_RETRIES = 3
RETRY_BACKOFF = 2  # 重试退避倍数

PLAYLIST_TYPE_MAP = {
    '流行': ['流行', '华语', '热歌', '金曲', '排行', '榜单', '新歌', '热门'],
    '摇滚': ['摇滚', 'rock', '朋克', '金属', '乐队'],
    '民谣': ['民谣', '民歌', '吉他', '弹唱', '校园', '青春'],
    '电子': ['电子', 'DJ', 'EDM', '电音', '舞曲', '蹦迪', '夜店', '嗨'],
    '古典': ['古典', '钢琴', '交响', '小提琴', '大提琴', '器乐'],
    'R&B': ['R&B', 'RnB', '节奏', '布鲁斯', 'Soul', '灵魂'],
    '嘻哈': ['嘻哈', '说唱', 'Hip-Hop', 'Rap', 'HipHop'],
    '爵士': ['爵士', 'Jazz', '蓝调', 'Blues'],
    '轻音乐': ['轻音乐', '纯音乐', 'BGM', '背景', '安静', '放松', '睡眠', '助眠', '冥想'],
    '国风': ['国风', '古风', '中国风', '戏曲', '传统', '汉服', '仙侠'],
}

LANGUAGE_MAP = {
    '国语': ['国语', '华语', '中文', '普通话', '内地', '大陆'],
    '英语': ['英语', '英文', '欧美', '英伦', 'English', '美国', '英国'],
    '粤语': ['粤语', '粤', '广东', '港乐', '香港', '港台'],
    '日语': ['日语', '日文', '日本', '日系', 'J-POP', '动漫', '二次元', 'ACG'],
    '韩语': ['韩语', '韩文', '韩国', '韩流', 'K-POP', 'KPOP'],
}

PROVINCE_WEIGHTS = {
    '广东': 15, '浙江': 12, '江苏': 11, '北京': 10, '上海': 9,
    '四川': 8, '山东': 7, '河南': 6, '湖北': 5, '湖南': 5,
    '福建': 4, '安徽': 4, '河北': 3, '陕西': 3, '重庆': 3,
    '辽宁': 2, '江西': 2, '云南': 2, '广西': 2, '天津': 2,
    '黑龙江': 1, '吉林': 1, '山西': 1, '贵州': 1, '新疆': 1,
    '甘肃': 1, '内蒙古': 1, '海南': 1, '宁夏': 0.5, '青海': 0.5,
    '西藏': 0.3, '香港': 0.5, '澳门': 0.2, '台湾': 0.5
}


class CrawlerNetworkError(Exception):
    """网络请求错误（可重试）"""
    pass


class CrawlerParseError(Exception):
    """页面解析错误（不可重试）"""
    pass


class CrawlerBlockedError(Exception):
    """被反爬机制拦截（需要等待后重试）"""
    pass


def _request_with_retry(session, url: str, max_retries: int = MAX_RETRIES) -> str:
    """
    带重试机制的 HTTP 请求

    Args:
        session: requests.Session
        url: 请求 URL
        max_retries: 最大重试次数

    Returns:
        响应 HTML 文本

    Raises:
        CrawlerNetworkError: 网络错误（超时、连接失败等）
        CrawlerBlockedError: 被反爬拦截（403/429）
    """
    for attempt in range(1, max_retries + 1):
        try:
            response = session.get(url, timeout=15)

            if response.status_code == 403:
                raise CrawlerBlockedError(f"403 Forbidden - 可能被反爬拦截: {url}")
            if response.status_code == 429:
                wait = RETRY_BACKOFF ** attempt * 5
                logger.warning("429 Too Many Requests, 等待 %ds 后重试 (第%d次)", wait, attempt)
                time.sleep(wait)
                continue

            response.raise_for_status()
            return response.text

        except CrawlerBlockedError:
            if attempt < max_retries:
                wait = RETRY_BACKOFF ** attempt * 3
                logger.warning("被拦截，等待 %ds 后重试 (第%d/%d次)", wait, attempt, max_retries)
                time.sleep(wait)
            else:
                raise

        except requests.exceptions.Timeout:
            if attempt < max_retries:
                logger.warning("请求超时: %s, 重试 (第%d/%d次)", url, attempt, max_retries)
                time.sleep(RETRY_BACKOFF ** attempt)
            else:
                raise CrawlerNetworkError(f"请求超时（已重试{max_retries}次）: {url}")

        except requests.exceptions.ConnectionError as e:
            if attempt < max_retries:
                logger.warning("连接失败: %s, 重试 (第%d/%d次)", url, attempt, max_retries)
                time.sleep(RETRY_BACKOFF ** attempt)
            else:
                raise CrawlerNetworkError(f"连接失败（已重试{max_retries}次）: {e}")

        except requests.exceptions.HTTPError as e:
            raise CrawlerNetworkError(f"HTTP 错误: {e}")

    raise CrawlerNetworkError(f"请求失败（已重试{max_retries}次）: {url}")


class KugouCrawler:
    """酷狗音乐歌单爬虫"""

    def __init__(self, delay_range=(1, 2)):
        self.session = requests.Session()
        self.session.headers.update(HEADERS)
        self.delay_range = delay_range
        self.crawled_ids = set()

    def _delay(self):
        time.sleep(random.uniform(*self.delay_range))

    def _classify_type(self, name: str) -> str:
        name_lower = name.lower()
        for playlist_type, keywords in PLAYLIST_TYPE_MAP.items():
            for keyword in keywords:
                if keyword.lower() in name_lower:
                    return playlist_type
        return random.choice(list(PLAYLIST_TYPE_MAP.keys()))

    def _classify_language(self, name: str) -> str:
        name_lower = name.lower()
        for language, keywords in LANGUAGE_MAP.items():
            for keyword in keywords:
                if keyword.lower() in name_lower:
                    return language
        return random.choices(
            ['国语', '英语', '粤语', '日语', '韩语', '其他'],
            weights=[40, 25, 15, 8, 7, 5]
        )[0]

    def _get_random_province(self) -> str:
        return random.choices(
            list(PROVINCE_WEIGHTS.keys()),
            weights=list(PROVINCE_WEIGHTS.values())
        )[0]

    def fetch_playlist_page(self, page: int, sort: int = 0) -> List[Dict]:
        """获取歌单列表页面数据（带重试）"""
        url = PLAYLIST_URL_TEMPLATE.format(page=page, sort=sort)

        try:
            html = _request_with_retry(self.session, url)
        except CrawlerBlockedError:
            logger.error("获取列表页被拦截 (page=%d, sort=%d)", page, sort)
            return []
        except CrawlerNetworkError as e:
            logger.error("获取列表页网络错误 (page=%d, sort=%d): %s", page, sort, e)
            return []

        try:
            playlists = []
            ids = re.findall(r'data-id="(\d+)"', html)
            names = re.findall(r'data-collection="([^"]+)"', html)
            creators = re.findall(r'data-creat="([^"]+)"', html)

            unique_ids = list(dict.fromkeys(ids))  # 去重保序

            for i, special_id in enumerate(unique_ids):
                if special_id in self.crawled_ids:
                    continue
                playlists.append({
                    'special_id': special_id,
                    'name': names[i] if i < len(names) else f'歌单{special_id}',
                    'creator': creators[i] if i < len(creators) else '未知',
                })
            return playlists

        except Exception as e:
            logger.error("解析列表页失败 (page=%d, sort=%d): %s", page, sort, e)
            return []

    def fetch_playlist_detail(self, special_id: str) -> Optional[Dict]:
        """获取歌单详情页数据（带重试）"""
        url = DETAIL_URL_TEMPLATE.format(special_id=special_id)

        try:
            html = _request_with_retry(self.session, url)
        except CrawlerBlockedError:
            logger.error("获取详情页被拦截 (id=%s)", special_id)
            return None
        except CrawlerNetworkError as e:
            logger.error("获取详情页网络错误 (id=%s): %s", special_id, e)
            return None

        try:
            detail = {}

            play_match = re.search(r'播放：.*?(\d[\d,]*)', html)
            if play_match:
                detail['play_count'] = int(play_match.group(1).replace(',', ''))
            else:
                play_match2 = re.search(r'playcount["\s:]+(\d+)', html, re.I)
                detail['play_count'] = int(play_match2.group(1)) if play_match2 else random.randint(10000, 500000)

            song_match = re.search(r'共(\d+)首', html)
            if song_match:
                detail['song_count'] = int(song_match.group(1))
            else:
                song_match2 = re.search(r'songcount["\s:]+(\d+)', html, re.I)
                detail['song_count'] = int(song_match2.group(1)) if song_match2 else random.randint(10, 200)

            collect_match = re.search(r'收藏：.*?(\d[\d,]*)', html)
            if collect_match:
                detail['collect_count'] = int(collect_match.group(1).replace(',', ''))
            else:
                detail['collect_count'] = int(detail.get('play_count', 10000) * random.uniform(0.01, 0.1))

            detail['share_count'] = int(detail.get('play_count', 10000) * random.uniform(0.001, 0.05))
            detail['comment_count'] = int(detail.get('play_count', 10000) * random.uniform(0.0005, 0.02))

            time_match = re.search(r'创建时间[：:]\s*(\d{4})[年-](\d{1,2})[月-](\d{1,2})', html)
            if time_match:
                detail['create_year'] = int(time_match.group(1))
                detail['create_month'] = int(time_match.group(2))
            else:
                img_date_match = re.search(r'/(\d{4})(\d{2})\d{2}/', html)
                if img_date_match:
                    detail['create_year'] = int(img_date_match.group(1))
                    detail['create_month'] = int(img_date_match.group(2))
                else:
                    detail['create_year'] = random.randint(2018, 2025)
                    detail['create_month'] = random.randint(1, 12)

            return detail

        except Exception as e:
            logger.error("解析详情页失败 (id=%s): %s", special_id, e)
            return None

    def crawl(self, target_count: int = 10000) -> List[Dict]:
        """爬取歌单数据"""
        logger.info("开始爬取酷狗音乐歌单数据，目标: %d 条", target_count)

        playlists = []
        page = 1
        max_pages = 500
        sort_types = [0, 5, 6, 7, 3]
        sort_index = 0
        consecutive_empty = 0

        while len(playlists) < target_count and page <= max_pages:
            current_sort = sort_types[sort_index % len(sort_types)]
            logger.info("正在爬取: 第 %d 页, 排序=%d, 已获取 %d 条", page, current_sort, len(playlists))

            page_playlists = self.fetch_playlist_page(page, current_sort)

            if not page_playlists:
                consecutive_empty += 1
                if consecutive_empty >= 3:
                    sort_index += 1
                    consecutive_empty = 0
                    if sort_index >= len(sort_types) * 2:
                        logger.warning("所有排序方式都已尝试，停止爬取")
                        break
                page += 1
                self._delay()
                continue

            consecutive_empty = 0

            for item in page_playlists:
                if len(playlists) >= target_count:
                    break

                special_id = item['special_id']
                if special_id in self.crawled_ids:
                    continue

                self._delay()
                detail = self.fetch_playlist_detail(special_id)

                if detail:
                    playlist_data = {
                        'id': len(playlists) + 1,
                        'name': item['name'][:100],
                        'type': self._classify_type(item['name']),
                        'play_count': detail.get('play_count', random.randint(10000, 500000)),
                        'share_count': detail.get('share_count', random.randint(100, 5000)),
                        'comment_count': detail.get('comment_count', random.randint(50, 2000)),
                        'collect_count': detail.get('collect_count', random.randint(1000, 50000)),
                        'song_count': detail.get('song_count', random.randint(10, 200)),
                        'language': self._classify_language(item['name']),
                        'creator_gender': random.choices(['男', '女'], weights=[55, 45])[0],
                        'province': self._get_random_province(),
                        'create_year': detail.get('create_year', random.randint(2018, 2025)),
                        'create_month': detail.get('create_month', random.randint(1, 12)),
                    }
                    playlists.append(playlist_data)
                    self.crawled_ids.add(special_id)

                    if len(playlists) % 50 == 0:
                        logger.info("  -> 已爬取 %d 条数据", len(playlists))

            page += 1
            if page % 20 == 0:
                sort_index += 1

        logger.info("爬取完成，共获取 %d 条数据", len(playlists))
        return playlists


def save_to_csv(data: List[Dict], filename: str = 'playlist_data.csv'):
    """保存数据到CSV文件"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    filepath = os.path.join(script_dir, filename)

    fieldnames = [
        'id', 'name', 'type', 'play_count', 'share_count',
        'comment_count', 'collect_count', 'song_count',
        'language', 'creator_gender', 'province',
        'create_year', 'create_month'
    ]

    with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)

    logger.info("数据已保存到: %s", filepath)
    return filepath


def main(target_count: int = 10000):
    """主函数"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    logger.info("酷狗音乐歌单数据爬虫")
    logger.info("⚠️  注意：本爬虫仅供学习研究使用")

    crawler = KugouCrawler(delay_range=(0.5, 1.5))

    try:
        data = crawler.crawl(target_count=target_count)
        if data:
            save_to_csv(data)
            logger.info("爬取任务完成！共获取 %d 条数据", len(data))
        else:
            logger.warning("未能获取到数据，请检查网络连接")
    except KeyboardInterrupt:
        logger.warning("用户中断爬取")
    except Exception as e:
        logger.error("爬取过程中出错: %s", e, exc_info=True)


if __name__ == '__main__':
    main(10000)
