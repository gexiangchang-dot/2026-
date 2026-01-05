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

document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('found-form');
    form.addEventListener('submit', handleFoundSubmit);
});

async function handleFoundSubmit(event) {
    event.preventDefault();
    
    const formData = new FormData(event.target);
    const data = Object.fromEntries(formData.entries());
    
    try {
        const response = await apiRequest('/found-items', {
            method: 'POST',
            body: JSON.stringify(data)
        });
        
        if (response.success) {
            alert('招领登记成功！');
            event.target.reset();
            loadAllFoundItems();
        }
    } catch (error) {
        alert('登记失败: ' + error.message);
    }
}

async function loadAllFoundItems() {
    try {
        const data = await apiRequest('/found-items');
        
        const container = document.getElementById('my-found-items-list');
        if (data.success && data.items.length > 0) {
            container.innerHTML = data.items.map(item => `
                <div class="item-card">
                    <span class="category">${item.category || '其他'}</span>
                    <h3>${item.item_name}</h3>
                    <p class="description">${item.description || '暂无描述'}</p>
                    <p class="location">📍 ${item.location || '未知地点'}</p>
                    <p class="time">🕒 ${formatDate(item.found_time)}</p>
                    <p>状态: <span class="status ${item.status}">${getStatusText(item.status)}</span></p>
                </div>
            `).join('');
        } else {
            container.innerHTML = '<p class="empty-message">暂无招领信息</p>';
        }
    } catch (error) {
        console.error('加载招领列表失败:', error);
    }
}

function getStatusText(status) {
    const statusMap = {
        'pending': '待匹配',
        'matched': '已匹配',
        'returned': '已归还'
    };
    return statusMap[status] || status;
}
