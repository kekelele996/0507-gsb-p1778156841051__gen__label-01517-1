/**
 * 酷狗音乐数据分析 - 主入口模块
 * 图表由 pyecharts 后端渲染，通过 iframe 嵌入
 */

document.addEventListener('DOMContentLoaded', init);

async function init() {
    console.log('🎵 酷狗音乐数据分析可视化大屏 - 初始化中...');

    updateTime();
    setInterval(updateTime, 1000);

    try {
        // 加载所有 pyecharts 图表 iframe
        loadAllChartIframes();

        // 加载核心指标和省份列表
        await Promise.all([
            loadCoreStats(),
            loadProvinceList(),
        ]);

        // 初始化年份选择器
        await initYearSelector();

        hideLoading();
        showToast('数据加载完成', 'success');
        console.log('✅ 初始化完成');
    } catch (error) {
        console.error('❌ 初始化失败:', error);
        showToast('数据加载失败，请刷新重试', 'error');
        hideLoading();
    }
}

/**
 * 加载所有 pyecharts 图表 iframe
 */
function loadAllChartIframes() {
    document.querySelectorAll('iframe.chart-iframe').forEach(iframe => {
        const src = iframe.getAttribute('data-src');
        if (src) {
            // 本地开发时使用完整 URL
            if (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1') {
                iframe.src = 'http://localhost:9999' + src;
            } else {
                iframe.src = src;
            }
        }
    });
}

/**
 * 加载核心数据指标
 */
async function loadCoreStats() {
    try {
        const data = await API.getCoreStats();
        animateNumber('maleCount', data.male_count);
        animateNumber('femaleCount', data.female_count);
        animateNumber('totalPlaylists', data.total_playlists);
        animateNumber('totalPlays', data.total_plays, true);
    } catch (error) {
        console.error('加载核心指标失败:', error);
    }
}

/**
 * 加载省份列表
 */
async function loadProvinceList(year) {
    try {
        const data = await API.getProvinceList(year);
        updateProvinceList(data.province_list);
    } catch (error) {
        console.error('加载省份列表失败:', error);
    }
}

/**
 * 更新省份列表 DOM
 */
function updateProvinceList(provinceData) {
    const container = document.getElementById('provinceList');
    if (!container) return;
    container.innerHTML = provinceData.map((item, index) => `
        <div class="province-item">
            <span class="province-rank" style="color: ${index < 3 ? '#ffd700' : '#808890'}">${index + 1}</span>
            <span class="province-name">${item.province}</span>
            <span class="province-value">${item.count}</span>
        </div>
    `).join('');
}

/**
 * 数字动画效果
 */
function animateNumber(elementId, targetValue, format = false) {
    const element = document.getElementById(elementId);
    if (!element) return;
    const duration = 1500;
    const startTime = performance.now();

    function update(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        const easeOutQuart = 1 - Math.pow(1 - progress, 4);
        const currentValue = Math.floor(targetValue * easeOutQuart);

        if (format) {
            element.textContent = formatLargeNumber(currentValue);
        } else {
            element.textContent = currentValue.toLocaleString();
        }
        if (progress < 1) requestAnimationFrame(update);
    }
    requestAnimationFrame(update);
}

function formatLargeNumber(num) {
    if (num >= 100000000) return (num / 100000000).toFixed(1) + '亿';
    if (num >= 10000) return (num / 10000).toFixed(0) + '万';
    return num.toLocaleString();
}

/**
 * 初始化年份选择器
 */
async function initYearSelector() {
    const select = document.getElementById('yearSelect');
    if (!select) return;

    try {
        const data = await API.getYears();
        data.years.forEach(year => {
            const option = document.createElement('option');
            option.value = year;
            option.textContent = `${year}年`;
            select.appendChild(option);
        });

        select.addEventListener('change', async (e) => {
            const year = e.target.value ? parseInt(e.target.value) : null;
            showToast(`正在加载${year ? year + '年' : '全部'}数据...`, 'info');

            // 更新地图 iframe
            const mapIframe = document.getElementById('chinaMapIframe');
            if (mapIframe) {
                const base = (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1')
                    ? 'http://localhost:9999' : '';
                mapIframe.src = base + '/api/chart/china-map' + (year ? '?year=' + year : '');
            }

            // 更新省份列表
            await loadProvinceList(year);
            showToast('地图数据更新完成', 'success');
        });
    } catch (error) {
        console.error('初始化年份选择器失败:', error);
    }
}

function updateTime() {
    const element = document.getElementById('currentTime');
    if (!element) return;
    const now = new Date();
    element.textContent = now.toLocaleString('zh-CN', {
        year: 'numeric', month: '2-digit', day: '2-digit',
        hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false
    });
}

function hideLoading() {
    const overlay = document.getElementById('loadingOverlay');
    if (overlay) overlay.classList.add('hidden');
}

function showToast(message, type = 'info') {
    const container = document.getElementById('toastContainer');
    if (!container) return;
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;
    container.appendChild(toast);
    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateY(20px)';
        setTimeout(() => toast.remove(), 300);
    }, 2000);
}

window.showToast = showToast;
window.hideLoading = hideLoading;
