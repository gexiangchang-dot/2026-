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
    const loadButton = document.getElementById('load-notifications-btn');
    loadButton.addEventListener('click', loadNotifications);
});

async function loadNotifications() {
    const userId = document.getElementById('user-id').value.trim();
    
    if (!userId) {
        alert('请输入学号');
        return;
    }
    
    const container = document.getElementById('notifications-container');
    container.innerHTML = '<p class="loading">加载中...</p>';
    
    try {
        const data = await apiRequest(`/notifications/${userId}`);
        
        if (data.success && data.notifications.length > 0) {
            container.innerHTML = data.notifications.map(notif => `
                <div class="notification-card ${!notif.is_read ? 'unread' : ''}">
                    <div class="notification-header">
                        <h3>通知 #${notif.id}</h3>
                        <span class="time">${formatDate(notif.created_at)}</span>
                    </div>
                    <p class="message">${notif.message}</p>
                    ${!notif.is_read ? `
                        <button class="btn btn-primary" onclick="markAsRead(${notif.id})">标记为已读</button>
                    ` : '<p style="color: #28a745; margin-top: 0.5rem;">✓ 已读</p>'}
                </div>
            `).join('');
        } else {
            container.innerHTML = '<p class="empty-message">暂无通知</p>';
        }
    } catch (error) {
        container.innerHTML = `<p class="error" style="color: #dc3545;">加载失败: ${error.message}</p>`;
    }
}

async function markAsRead(notificationId) {
    try {
        const response = await apiRequest(`/notifications/${notificationId}/read`, {
            method: 'PUT'
        });
        
        if (response.success) {
            const userId = document.getElementById('user-id').value.trim();
            loadNotifications();
        }
    } catch (error) {
        alert('标记失败: ' + error.message);
    }
}
