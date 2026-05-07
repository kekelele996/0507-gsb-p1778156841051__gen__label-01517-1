/**
 * 酷狗音乐数据分析 - API 接口模块
 * 图表由 pyecharts 在后端生成，前端仅需请求数据接口
 */

const API_BASE_URL = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'
    ? 'http://localhost:9999/api'
    : '/api';

/**
 * 通用 JSON 请求方法
 */
async function request(endpoint, params = {}) {
    const url = new URL(`${API_BASE_URL}${endpoint}`, window.location.origin);
    Object.keys(params).forEach(key => {
        if (params[key] !== undefined && params[key] !== null && params[key] !== '') {
            url.searchParams.append(key, params[key]);
        }
    });

    const response = await fetch(url.toString(), {
        method: 'GET',
        headers: { 'Content-Type': 'application/json' },
    });

    if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
    const result = await response.json();
    if (result.code !== 200) throw new Error(result.message || '请求失败');
    return result.data;
}

/**
 * API 接口集合
 */
const API = {
    getCoreStats: () => request('/playlist/core-stats'),
    getProvinceList: (year) => request('/playlist/province-list', { year }),
    getYears: () => request('/playlist/years'),
    healthCheck: () => request('/health'),
};

window.API = API;
window.API_BASE_URL = API_BASE_URL;
