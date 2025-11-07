// API基础URL
const API_BASE_URL = 'http://localhost:5001/api';
let socket = null;
let currentUser = null;
let categories = [];
let currentQuestionId = null;
let currentFilters = {
    category_id: null,
    status: null
};

// 页面加载时初始化
document.addEventListener('DOMContentLoaded', () => {
    // 检查是否已登录
    const token = localStorage.getItem('teacher_token');
    const user = localStorage.getItem('teacher_user');
    
    if (token && user) {
        currentUser = JSON.parse(user);
        showMainSection();
        initWebSocket();
    } else {
        showLoginSection();
    }
    
    // 绑定事件
    bindEvents();
});

// 绑定事件
function bindEvents() {
    // 登录表单
    document.getElementById('loginForm').addEventListener('submit', handleLogin);
    document.getElementById('registerForm').addEventListener('submit', handleRegister);
    document.getElementById('showRegister').addEventListener('click', (e) => {
        e.preventDefault();
        document.getElementById('loginSection').style.display = 'none';
        document.getElementById('registerSection').style.display = 'block';
    });
    document.getElementById('showLogin').addEventListener('click', (e) => {
        e.preventDefault();
        document.getElementById('registerSection').style.display = 'none';
        document.getElementById('loginSection').style.display = 'block';
    });
    
    // 筛选器
    document.getElementById('applyFilter').addEventListener('click', applyFilters);
    document.getElementById('resetFilter').addEventListener('click', resetFilters);
    
    // 回复表单
    document.getElementById('replyForm').addEventListener('submit', handleSubmitReply);
    
    // 退出登录
    document.getElementById('logoutBtn').addEventListener('click', handleLogout);
    
    // 模态框关闭
    document.querySelector('.close').addEventListener('click', () => {
        document.getElementById('questionModal').style.display = 'none';
        currentQuestionId = null;
    });
    
    window.addEventListener('click', (e) => {
        const modal = document.getElementById('questionModal');
        if (e.target === modal) {
            modal.style.display = 'none';
            currentQuestionId = null;
        }
    });
}

// 登录处理
async function handleLogin(e) {
    e.preventDefault();
    const username = document.getElementById('loginUsername').value;
    const password = document.getElementById('loginPassword').value;
    
    try {
        const response = await fetch(`${API_BASE_URL}/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ username, password })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            if (data.user.role !== 'teacher') {
                alert('请使用教师账号登录');
                return;
            }
            
            localStorage.setItem('teacher_token', data.access_token);
            localStorage.setItem('teacher_user', JSON.stringify(data.user));
            currentUser = data.user;
            
            showMainSection();
            initWebSocket();
            showNotification('登录成功');
        } else {
            alert(data.error || '登录失败');
        }
    } catch (error) {
        console.error('登录错误:', error);
        alert('登录失败，请检查网络连接');
    }
}

// 注册处理
async function handleRegister(e) {
    e.preventDefault();
    const username = document.getElementById('registerUsername').value;
    const password = document.getElementById('registerPassword').value;
    const realName = document.getElementById('registerRealName').value;
    const email = document.getElementById('registerEmail').value;
    
    try {
        const response = await fetch(`${API_BASE_URL}/register`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                username,
                password,
                role: 'teacher',
                real_name: realName,
                email: email
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showNotification('注册成功，请登录');
            document.getElementById('registerSection').style.display = 'none';
            document.getElementById('loginSection').style.display = 'block';
            document.getElementById('loginForm').reset();
        } else {
            alert(data.error || '注册失败');
        }
    } catch (error) {
        console.error('注册错误:', error);
        alert('注册失败，请检查网络连接');
    }
}

// 显示主功能区域
async function showMainSection() {
    document.getElementById('loginSection').style.display = 'none';
    document.getElementById('registerSection').style.display = 'none';
    document.getElementById('mainSection').style.display = 'block';
    document.getElementById('username').textContent = currentUser.username;
    
    // 加载分类
    await loadCategories();
    
    // 加载问题列表
    await loadQuestions();
}

// 加载分类
async function loadCategories() {
    try {
        const token = localStorage.getItem('teacher_token');
        const response = await fetch(`${API_BASE_URL}/categories`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (response.ok) {
            categories = await response.json();
            const select = document.getElementById('filterCategory');
            select.innerHTML = '<option value="">全部分类</option>';
            categories.forEach(cat => {
                const option = document.createElement('option');
                option.value = cat.id;
                option.textContent = cat.name;
                select.appendChild(option);
            });
        }
    } catch (error) {
        console.error('加载分类错误:', error);
    }
}

// 应用筛选
function applyFilters() {
    const categoryId = document.getElementById('filterCategory').value;
    const status = document.getElementById('filterStatus').value;
    
    currentFilters = {
        category_id: categoryId ? parseInt(categoryId) : null,
        status: status || null
    };
    
    loadQuestions();
}

// 重置筛选
function resetFilters() {
    document.getElementById('filterCategory').value = '';
    document.getElementById('filterStatus').value = '';
    currentFilters = {
        category_id: null,
        status: null
    };
    loadQuestions();
}

// 加载问题列表
async function loadQuestions() {
    try {
        const token = localStorage.getItem('teacher_token');
        let url = `${API_BASE_URL}/questions`;
        const params = new URLSearchParams();
        
        if (currentFilters.category_id) {
            params.append('category_id', currentFilters.category_id);
        }
        if (currentFilters.status) {
            params.append('status', currentFilters.status);
        }
        
        if (params.toString()) {
            url += '?' + params.toString();
        }
        
        const response = await fetch(url, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (response.ok) {
            const questions = await response.json();
            displayQuestions(questions);
        }
    } catch (error) {
        console.error('加载问题错误:', error);
    }
}

// 显示问题列表
function displayQuestions(questions) {
    const container = document.getElementById('questionsList');
    
    if (questions.length === 0) {
        container.innerHTML = '<p class="loading">暂无问题</p>';
        return;
    }
    
    container.innerHTML = questions.map(q => `
        <div class="question-item" onclick="showQuestionDetail(${q.id})">
            <h3>${q.category_name || '未知分类'}</h3>
            <div class="question-meta">
                <span>提交时间: ${new Date(q.created_at).toLocaleString('zh-CN')}</span>
                <span class="question-status status-${q.status}">${getStatusText(q.status)}</span>
                ${q.reply_count > 0 ? `<span>回复数: ${q.reply_count}</span>` : ''}
            </div>
            <div class="question-preview">${q.content.substring(0, 150)}${q.content.length > 150 ? '...' : ''}</div>
        </div>
    `).join('');
}

// 显示问题详情
async function showQuestionDetail(questionId) {
    currentQuestionId = questionId;
    
    try {
        const token = localStorage.getItem('teacher_token');
        const response = await fetch(`${API_BASE_URL}/questions/${questionId}`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (response.ok) {
            const question = await response.json();
            displayQuestionDetail(question);
            document.getElementById('questionModal').style.display = 'block';
        }
    } catch (error) {
        console.error('加载问题详情错误:', error);
    }
}

// 显示问题详情
function displayQuestionDetail(question) {
    const container = document.getElementById('questionDetail');
    
    const repliesHtml = question.replies && question.replies.length > 0
        ? question.replies.map(r => `
            <div class="reply-item">
                <div class="reply-meta">
                    <span>${r.teacher_name || '教师'}</span>
                    <span>${new Date(r.created_at).toLocaleString('zh-CN')}</span>
                </div>
                <div class="reply-content">${r.content}</div>
            </div>
        `).join('')
        : '<p style="color: #666; margin-top: 20px;">暂无回复</p>';
    
    container.innerHTML = `
        <div class="question-item">
            <h3>${question.category_name || '未知分类'}</h3>
            <div class="question-meta">
                <span>提交时间: ${new Date(question.created_at).toLocaleString('zh-CN')}</span>
                <span class="question-status status-${question.status}">${getStatusText(question.status)}</span>
            </div>
            <div class="question-preview" style="margin-top: 15px; white-space: pre-wrap;">${question.content}</div>
        </div>
        <h3 style="margin-top: 30px; margin-bottom: 15px;">已有回复</h3>
        ${repliesHtml}
    `;
    
    // 重置回复表单
    document.getElementById('replyForm').reset();
    document.getElementById('replyError').textContent = '';
}

// 提交回复
async function handleSubmitReply(e) {
    e.preventDefault();
    
    if (!currentQuestionId) {
        alert('请先选择一个问题');
        return;
    }
    
    const content = document.getElementById('replyContent').value.trim();
    const replyError = document.getElementById('replyError');
    
    // 前端验证
    if (!content) {
        replyError.textContent = '回复内容不能为空';
        return;
    }
    
    if (content.length < 5) {
        replyError.textContent = '回复内容至少需要5个字符';
        return;
    }
    
    if (content.length > 2000) {
        replyError.textContent = '回复内容不能超过2000个字符';
        return;
    }
    
    replyError.textContent = '';
    
    try {
        const token = localStorage.getItem('teacher_token');
        const response = await fetch(`${API_BASE_URL}/questions/${currentQuestionId}/replies`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({
                content: content
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showNotification('回复提交成功');
            document.getElementById('replyForm').reset();
            // 刷新问题详情
            await showQuestionDetail(currentQuestionId);
            // 刷新问题列表
            await loadQuestions();
        } else {
            alert(data.error || '提交失败');
        }
    } catch (error) {
        console.error('提交回复错误:', error);
        alert('提交失败，请检查网络连接');
    }
}

// 获取状态文本
function getStatusText(status) {
    const statusMap = {
        'pending': '待回复',
        'answered': '已回复',
        'closed': '已关闭'
    };
    return statusMap[status] || status;
}

// 初始化WebSocket
function initWebSocket() {
    const token = localStorage.getItem('teacher_token');
    
    socket = io('http://localhost:5001', {
        auth: { token: token },
        transports: ['websocket', 'polling']
    });
    
    socket.on('connect', () => {
        console.log('WebSocket连接成功');
        document.getElementById('onlineStatus').classList.remove('offline');
        document.getElementById('onlineStatus').classList.add('online');
    });
    
    socket.on('connected', (data) => {
        console.log('WebSocket已连接:', data);
        showNotification('已连接到服务器', 'success');
    });
    
    socket.on('new_question', (data) => {
        showNotification('收到新的学生问题！', 'warning');
        loadQuestions();
    });
    
    socket.on('disconnect', () => {
        document.getElementById('onlineStatus').classList.remove('online');
        document.getElementById('onlineStatus').classList.add('offline');
        showNotification('WebSocket连接断开', 'error');
    });
    
    socket.on('error', (data) => {
        console.error('WebSocket错误:', data);
        showNotification('WebSocket错误: ' + (data.message || '未知错误'), 'error');
    });
}

// 退出登录
function handleLogout() {
    if (socket) {
        socket.disconnect();
    }
    localStorage.removeItem('teacher_token');
    localStorage.removeItem('teacher_user');
    currentUser = null;
    showLoginSection();
    showNotification('已退出登录');
}

// 显示登录区域
function showLoginSection() {
    document.getElementById('mainSection').style.display = 'none';
    document.getElementById('registerSection').style.display = 'none';
    document.getElementById('loginSection').style.display = 'block';
}

// 显示通知
function showNotification(message, type = 'success') {
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.remove();
    }, 3000);
}

