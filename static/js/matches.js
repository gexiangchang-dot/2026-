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
    const loadButton = document.getElementById('load-matches-btn');
    loadButton.addEventListener('click', loadMatches);
});

async function loadMatches() {
    const userId = document.getElementById('user-id').value.trim();
    
    if (!userId) {
        alert('请输入学号');
        return;
    }
    
    const container = document.getElementById('matches-container');
    container.innerHTML = '<p class="loading">加载中...</p>';
    
    try {
        const data = await apiRequest(`/matches/${userId}`);
        
        if (data.success && data.matches.length > 0) {
            container.innerHTML = data.matches.map(match => `
                <div class="match-card">
                    <div class="match-header">
                        <h3>匹配 #${match.match_id}</h3>
                        <div>
                            <span class="similarity">相似度: ${(match.similarity * 100).toFixed(1)}%</span>
                            <span class="status ${match.status}">${getStatusText(match.status)}</span>
                        </div>
                    </div>
                    <div class="match-items">
                        <div class="match-item">
                            <h4>失物信息</h4>
                            <p><strong>物品:</strong> ${match.lost_item.item_name}</p>
                            <p><strong>描述:</strong> ${match.lost_item.description || '暂无描述'}</p>
                        </div>
                        <div class="match-item">
                            <h4>招领信息</h4>
                            <p><strong>物品:</strong> ${match.found_item.item_name}</p>
                            <p><strong>描述:</strong> ${match.found_item.description || '暂无描述'}</p>
                        </div>
                    </div>
                    <div class="match-actions">
                        <p class="time">匹配时间: ${formatDate(match.created_at)}</p>
                        ${match.status === 'pending' ? `
                            <button class="btn btn-success" onclick="confirmMatch(${match.match_id})">确认匹配</button>
                            <button class="btn btn-danger" onclick="rejectMatch(${match.match_id})">拒绝匹配</button>
                        ` : ''}
                    </div>
                </div>
            `).join('');
        } else {
            container.innerHTML = '<p class="empty-message">暂无匹配结果</p>';
        }
    } catch (error) {
        container.innerHTML = `<p class="error" style="color: #dc3545;">加载失败: ${error.message}</p>`;
    }
}

async function confirmMatch(matchId) {
    if (!confirm('确认这个匹配吗？')) {
        return;
    }
    
    try {
        const response = await apiRequest(`/matches/${matchId}/confirm`, {
            method: 'POST'
        });
        
        if (response.success) {
            alert('匹配已确认！');
            const userId = document.getElementById('user-id').value.trim();
            loadMatches();
        }
    } catch (error) {
        alert('确认失败: ' + error.message);
    }
}

async function rejectMatch(matchId) {
    if (!confirm('拒绝这个匹配吗？')) {
        return;
    }
    
    alert('拒绝功能待实现');
}

function getStatusText(status) {
    const statusMap = {
        'pending': '待确认',
        'confirmed': '已确认',
        'rejected': '已拒绝'
    };
    return statusMap[status] || status;
}
