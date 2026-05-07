#!/bin/bash
# Docker 容器启动脚本
# 1. 先尝试爬取真实数据（如果启用）
# 2. 检查数据量，不足1万条则用模拟数据补齐
# 3. 启动 Flask 服务

set -e

echo "=========================================="
echo "  酷狗音乐数据分析平台 - 启动中..."
echo "=========================================="

DATA_FILE="/app/data/playlist_data.csv"
TARGET_COUNT=${TARGET_COUNT:-10000}

# 统计当前数据量
current_count=0
if [ -f "$DATA_FILE" ]; then
    current_count=$(($(wc -l < "$DATA_FILE") - 1))
    if [ "$current_count" -lt 0 ]; then
        current_count=0
    fi
fi
echo "当前数据量: ${current_count} 条"

# 如果启用了爬虫且数据不足，先尝试爬取
if [ "${FORCE_CRAWL}" = "true" ] && [ "$current_count" -lt "$TARGET_COUNT" ]; then
    echo "FORCE_CRAWL=true，尝试爬取真实数据..."
    python -c "
from data.crawler import KugouCrawler, save_to_csv
try:
    crawler = KugouCrawler(delay_range=(0.5, 1.5))
    data = crawler.crawl(target_count=${TARGET_COUNT})
    if data:
        save_to_csv(data)
        print(f'爬取完成: {len(data)} 条')
    else:
        print('爬取未获取到数据，将使用模拟数据补充')
except Exception as e:
    print(f'爬取失败: {e}，将使用模拟数据补充')
" || echo "爬虫执行异常，继续使用模拟数据补充"
fi

# 确保数据量达到目标（不足部分用模拟数据补齐）
echo "检查并补充数据至 ${TARGET_COUNT} 条..."
python -c "
from data.generate_data import ensure_data
ensure_data(target_count=${TARGET_COUNT})
"

# 最终数据量确认
final_count=$(($(wc -l < "$DATA_FILE") - 1))
echo "=========================================="
echo "  数据准备完成: ${final_count} 条"
echo "  启动 Flask API 服务..."
echo "=========================================="

# 启动 Flask 服务
exec python app.py
