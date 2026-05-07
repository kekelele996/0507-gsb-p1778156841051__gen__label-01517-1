# 酷狗音乐数据分析与可视化大屏 - 项目设计文档

## 1. 系统架构

```mermaid
flowchart TD
    subgraph 数据层
        A[酷狗数据爬虫] --> B[CSV数据文件]
        B --> C[数据清洗与处理]
    end
    
    subgraph 后端服务
        C --> D[Flask API Server]
        D --> E[数据分析模块]
        E --> F[pyecharts图表生成]
        F --> F1[返回图表HTML]
    end
    
    subgraph 前端展示
        F1 --> G[可视化大屏 CSS/HTML/JS]
        G --> H[iframe嵌入pyecharts图表]
        G --> I[地图组件]
        G --> J[数据指标卡片]
    end
```

## 2. 功能模块设计

```mermaid
flowchart LR
    subgraph 左侧模块
        L1[最受欢迎歌单类型排行-柱状图]
        L2[歌单分享量和评论数变化-折线图]
        L3[歌单歌曲数量范围-环形图]
    end
    
    subgraph 中间模块
        M1[核心数据指标区]
        M2[地域分布-中国地图]
        M3[年份筛选器]
    end
    
    subgraph 右侧模块
        R1[最受欢迎歌单TOP5-条形图]
        R2[歌单收藏量变化-折线图]
        R3[语种类别播放量-饼图]
    end
```

## 3. 数据结构设计

### 3.1 歌单数据 (playlist_data.csv)
| 字段名 | 类型 | 说明 |
|--------|------|------|
| id | int | 歌单ID |
| name | string | 歌单名称 |
| type | string | 歌单类型(流行/摇滚/民谣等) |
| play_count | int | 播放量 |
| share_count | int | 分享量 |
| comment_count | int | 评论数 |
| collect_count | int | 收藏量 |
| song_count | int | 歌曲数量 |
| language | string | 语种(国语/英语/粤语等) |
| creator_gender | string | 创建者性别 |
| province | string | 创建者省份 |
| create_year | int | 创建年份 |
| create_month | int | 创建月份 |

## 4. API接口设计

| 接口路径 | 方法 | 说明 |
|----------|------|------|
| /api/playlist/type-ranking | GET | 歌单类型热度排行 |
| /api/playlist/monthly-trend | GET | 月度分享/评论趋势 |
| /api/playlist/song-count-dist | GET | 歌曲数量分布 |
| /api/playlist/core-stats | GET | 核心数据指标 |
| /api/playlist/province-dist | GET | 省份分布数据 |
| /api/playlist/top5 | GET | TOP5热门歌单 |
| /api/playlist/collect-trend | GET | 收藏量变化趋势 |
| /api/playlist/language-dist | GET | 语种播放量分布 |

## 5. UI/UX 规范

### 5.1 配色方案
- 主背景色: #0a1a2e (深蓝色)
- 次背景色: #0d2137 (稍浅蓝)
- 卡片背景: rgba(13, 33, 55, 0.8)
- 主题色: #00d4ff (青色)
- 辅助色: #ffd700 (金色)
- 文字主色: #ffffff
- 文字次色: rgba(255, 255, 255, 0.7)

### 5.2 字体规范
- 标题字体: 24px, bold
- 副标题: 16px, medium
- 正文: 14px, regular
- 数据数字: 32px, bold

### 5.3 卡片样式
- 圆角: 8px
- 边框: 1px solid rgba(0, 212, 255, 0.3)
- 阴影: 0 4px 20px rgba(0, 0, 0, 0.3)
- 内边距: 16px
