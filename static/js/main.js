const API_BASE_URL = 'http://localhost:5000/api';

async function apiRequest(endpoint, options = {}) {
    try {
        const response = await fetch(`${API_BASE_URL}${endpoint}`, {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || '请求失败');
        }
        
        return data;
    } catch (error) {
        console.error('API请求错误:', error);
        throw error;
    }
}

function formatDate(dateString) {
    if (!dateString) return '未知';
    const date = new Date(dateString);
    return date.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
    });
}

function showLoading(containerId) {
    const container = document.getElementById(containerId);
    if (container) {
        container.innerHTML = '<p class="loading">加载中...</p>';
    }
}

function showError(containerId, message) {
    const container = document.getElementById(containerId);
    if (container) {
        container.innerHTML = `<p class="error" style="color: #dc3545;">${message}</p>`;
    }
}

function showEmpty(containerId, message = '暂无数据') {
    const container = document.getElementById(containerId);
    if (container) {
        container.innerHTML = `<p class="empty-message">${message}</p>`;
    }
}

document.addEventListener('DOMContentLoaded', async () => {
    try {
        await loadRecentLostItems();
        await loadRecentFoundItems();
    } catch (error) {
        console.error('加载首页数据失败:', error);
    }
});

async function loadRecentLostItems() {
    try {
        showLoading('recent-lost-items');
        const data = await apiRequest('/lost-items');
        
        const container = document.getElementById('recent-lost-items');
        if (data.success && data.items.length > 0) {
            const recentItems = data.items.slice(0, 6);
            container.innerHTML = recentItems.map(item => `
                <div class="item-card">
                    <span class="category">${item.category || '其他'}</span>
                    <h3>${item.item_name}</h3>
                    <p class="description">${item.description || '暂无描述'}</p>
                    <p class="location">📍 ${item.location || '未知地点'}</p>
                    <p class="time">🕒 ${formatDate(item.lost_time)}</p>
                </div>
            `).join('');
        } else {
            showEmpty('recent-lost-items', '暂无失物信息');
        }
    } catch (error) {
        showError('recent-lost-items', '加载失败: ' + error.message);
    }
}

async function loadRecentFoundItems() {
    try {
        showLoading('recent-found-items');
        const data = await apiRequest('/found-items');
        
        const container = document.getElementById('recent-found-items');
        if (data.success && data.items.length > 0) {
            const recentItems = data.items.slice(0, 6);
            container.innerHTML = recentItems.map(item => `
                <div class="item-card">
                    <span class="category">${item.category || '其他'}</span>
                    <h3>${item.item_name}</h3>
                    <p class="description">${item.description || '暂无描述'}</p>
                    <p class="location">📍 ${item.location || '未知地点'}</p>
                    <p class="time">🕒 ${formatDate(item.found_time)}</p>
                </div>
            `).join('');
        } else {
            showEmpty('recent-found-items', '暂无招领信息');
        }
    } catch (error) {
        showError('recent-found-items', '加载失败: ' + error.message);
    }
}
