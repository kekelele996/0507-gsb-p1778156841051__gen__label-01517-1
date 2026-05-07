# 酷狗音乐数据分析与可视化大屏

基于 Python + Flask + pyecharts + CSS/HTML/JavaScript 的酷狗音乐歌单数据分析可视化大屏毕业设计项目。

图表由后端 pyecharts 生成 HTML，前端通过 iframe 嵌入展示，结合 CSS/HTML/JavaScript 实现大屏布局和交互。

## 数据来源说明

### 为什么使用模拟数据

本项目最初设计了爬虫（`backend/data/crawler.py`）从酷狗音乐官网爬取真实歌单数据，但在实际开发中发现以下问题，导致爬虫无法获取到完整可用的真实数据：

1. **酷狗音乐页面结构变更频繁**：爬虫通过正则表达式匹配 HTML 中的 `data-id`、`data-collection` 等属性提取数据，但酷狗官网的前端页面结构经常调整，导致正则匹配失效，无法稳定获取歌单列表
2. **关键字段无法从页面获取**：即使爬取成功，酷狗音乐的歌单页面也不提供以下字段，只能靠估算或随机生成：
   - 分享量、评论数：页面不展示，只能根据播放量按比例估算
   - 歌单类型、语种：酷狗页面无明确分类标签，只能通过歌单名称关键词猜测（如名称含"摇滚"则归为摇滚类）
   - 创建者性别：API 不提供，按 55:45 男女比例随机生成
   - 创建者省份：API 不提供，按中国互联网用户地域分布加权随机生成
3. **反爬机制限制**：酷狗音乐对高频请求有限制，大量爬取容易触发封禁，难以稳定获取 10000 条数据
4. **数据合规考虑**：大规模爬取音乐平台数据存在法律风险，不适合在毕业设计中实际执行

综上，项目实际使用模拟数据生成器（`backend/data/generate_data.py`）生成全部 10000 条数据。爬虫代码保留在项目中作为技术方案的展示，但默认不启用。

### 模拟数据生成

使用算法生成符合真实分布特征的模拟数据：

```bash
cd backend/data
python generate_data.py
```

**模拟数据参数**：

| 特性 | 说明 |
|------|------|
| 数据量 | 10000 条模拟歌单记录 |
| 时间范围 | 2013-2025 年 |
| 类型分布 | 流行、摇滚、民谣、电子等 10 种类型 |
| 语种分布 | 国语 40%、英语 25%、粤语 15%、日语 8%、韩语 7%、其他 5% |
| 地域分布 | 按中国各省份互联网用户分布加权 |

**各字段生成方式**：

| 字段 | 生成方式 | 说明 |
|------|----------|------|
| 歌单名称 | 模板随机组合 | 按类型从预设模板库中随机生成 |
| 播放量 | 对数正态分布 | 符合幂律分布特征，流行类型有更高的乘数 |
| 分享量/评论数/收藏量 | 按播放量比例 | 在播放量基础上乘以随机比例系数 |
| 歌曲数量 | 加权随机 | 10-50 首占 35%，51-100 首占 30%，以此类推 |
| 歌单类型 | 加权随机 | 流行 25%、电子 15%、轻音乐 12% 等 |
| 语种 | 加权随机 | 国语 40%、英语 25%、粤语 15% 等 |
| 创建者性别 | 随机 | 男 55%、女 45% |
| 省份 | 加权随机 | 按各省互联网用户占比分布 |
| 创建年份 | 加权随机 | 近年权重更高，2024 年最多 |
| 创建月份 | 均匀随机 | 1-12 月等概率 |

> ⚠️ 模拟数据仅供演示和开发测试使用，不代表真实用户行为。所有数值均为算法生成，数据分布特征参考行业报告但未经严格验证。

### 爬虫代码说明（仅供参考）

爬虫代码位于 `backend/data/crawler.py`，可通过以下方式尝试运行：

```bash
cd backend/data
python crawler.py
```

也可在 Docker 启动时通过环境变量触发：

```bash
FORCE_CRAWL=true docker compose up --build
```

但由于上述原因，爬虫大概率无法正常工作。即使部分数据爬取成功，超过一半的字段仍然是估算或随机生成的，与纯模拟数据的可靠性差异不大。

> 📖 详细的数据爬取技术文档请参阅：[docs/data_crawling.md](docs/data_crawling.md)

---

## How to Run

### 方式一：Docker 一键启动（推荐）

```bash
# 构建并启动所有服务
docker-compose up --build -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

Docker 启动时不会自动执行爬虫，但有两种情况会触发：

FORCE_CRAWL=true 时 — docker-compose.yml 里默认设的是 false，所以正常启动不会爬。如果你想强制爬取，把环境变量改成 true 就行。

数据文件不存在时 — app.py 启动后会调用 get_data() 预加载数据，如果发现 playlist_data.csv 不存在，就会自动调爬虫去抓 10000 条数据。

因为项目里已经自带了 
playlist_data.csv
，而且 docker-compose.yml 把 ./backend/data 挂载到了容器的 /app/data，所以正常 docker compose up 启动后会直接用现有的 CSV，不会触发爬虫。

想手动触发爬虫的话，启动时加上环境变量就行：

FORCE_CRAWL=true docker compose up --build

### 方式二：本地开发启动

```bash
# 1. 启动后端
cd backend
pip install -r requirements.txt
python app.py

# 2. 启动前端（新终端）
cd frontend-user
# 使用任意静态服务器，如 Python
python -m http.server 8081
```

## Services

| 服务 | 端口 | 说明 |
|------|------|------|
| 前端大屏 | 8081 | http://localhost:8081 |
| 后端API | 9999 | http://localhost:9999/api |

## 测试账号

本项目为数据可视化大屏，无需登录账号。

直接访问 http://localhost:8081 即可查看可视化大屏。

## 题目内容

我要做一个基于 Python 的酷狗数据的分析与可视化的毕业设计。

- **最受欢迎的歌单类型排行**：用柱状图展示不同类型歌单的热度排名（比如流行、摇滚等）
- **歌单分享量和评论数变化**：折线图呈现全年（1-12 月）歌单的分享、评论数据趋势，区分 "分享量""评论数" 两条曲线
- **歌单歌曲数量范围**：环形图 + 分类说明，展示不同歌曲数量区间（如 0-50、150-500 等）的歌单占比情况
- **核心数据指标区**：展示 2025 年创建歌单的关键数据：男生创建歌单数、女生创建歌单数
- **地域分布模块**：中国地图 + 省份列表，呈现各地区创建歌单的数量分布（比如浙江 222、四川 91 等），并支持按年份（2013-2025）筛选
- **右侧数据模块组**：
  - 最受欢迎的歌单 TOP5：横向条形图展示热度前五的歌单及播放量
  - 歌单收藏量变化：折线图呈现收藏量的波动趋势
  - 语种类别歌单播放量：饼图展示不同语种（国语、英语等）歌单的播放占比

---

## 项目结构

```
├── backend/                    # 后端服务
│   ├── app.py                 # Flask 主应用 + pyecharts 图表接口
│   ├── charts/                # pyecharts 图表模块
│   │   ├── __init__.py
│   │   ├── base.py            # 公共配置（配色、工具函数）
│   │   ├── type_ranking.py    # 类型排行柱状图
│   │   ├── monthly_trend.py   # 月度趋势折线图
│   │   ├── song_count.py      # 歌曲数量分布环形图
│   │   ├── china_map.py       # 中国地图
│   │   ├── top5.py            # TOP5 条形图
│   │   ├── collect_trend.py   # 收藏趋势折线图
│   │   └── language.py        # 语种分布饼图
│   ├── data/
│   │   ├── crawler.py         # 酷狗音乐数据爬虫（仅供参考）
│   │   ├── generate_data.py   # 模拟数据生成脚本
│   │   └── playlist_data.csv  # 歌单数据（10000条）
│   ├── requirements.txt       # Python 依赖
│   └── Dockerfile
├── frontend-user/              # 前端可视化大屏
│   ├── index.html             # 主页面（iframe 嵌入 pyecharts 图表）
│   ├── css/
│   │   └── style.css          # 样式文件
│   ├── js/
│   │   ├── api.js             # API 接口
│   │   └── main.js            # 主入口（加载图表、指标、交互）
│   ├── nginx.conf             # Nginx 配置
│   └── Dockerfile
├── docs/
│   ├── project_design.md      # 项目设计文档
│   └── data_crawling.md       # 数据爬取文档
├── docker-compose.yml         # Docker 编排
├── .gitignore
└── README.md
```

## 技术栈

- **后端**: Python 3.11 + Flask + Pandas + pyecharts
- **前端**: HTML5 + CSS3 + JavaScript（图表由 pyecharts 后端渲染）
- **部署**: Docker + Nginx

## 功能特性

- ✅ 支持真实数据爬取（酷狗音乐API）
- ✅ 支持模拟数据生成（10000条）
- ✅ 7个可视化图表模块
- ✅ 响应式布局适配
- ✅ 年份筛选交互
- ✅ 数字动画效果
- ✅ 深色科技风主题
- ✅ Docker 一键部署

## API 接口

| 接口 | 说明 |
|------|------|
| GET /api/playlist/core-stats | 核心数据指标（JSON） |
| GET /api/playlist/province-list?year=2025 | 省份列表数据（JSON，支持年份筛选） |
| GET /api/playlist/years | 可用年份列表（JSON） |
| GET /api/chart/type-ranking | 歌单类型排行柱状图（pyecharts HTML） |
| GET /api/chart/monthly-trend | 月度分享/评论趋势折线图（pyecharts HTML） |
| GET /api/chart/song-count | 歌曲数量分布环形图（pyecharts HTML） |
| GET /api/chart/china-map?year=2025 | 中国地图（pyecharts HTML，支持年份筛选） |
| GET /api/chart/top5 | TOP5热门歌单条形图（pyecharts HTML） |
| GET /api/chart/collect-trend | 收藏量变化趋势折线图（pyecharts HTML） |
| GET /api/chart/language | 语种播放量分布饼图（pyecharts HTML） |
