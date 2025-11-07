// API基础URL
const API_BASE_URL = 'http://localhost:5001/api';
let socket = null;
let currentUser = null;
let categories = [];

// 页面加载时初始化
document.addEventListener('DOMContentLoaded', () => {
    // 检查是否已登录
    const token = localStorage.getItem('token');
    const user = localStorage.getItem('user');
    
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
    
    // 问题表单
    document.getElementById('questionForm').addEventListener('submit', handleSubmitQuestion);
    
    // 退出登录
    document.getElementById('logoutBtn').addEventListener('click', handleLogout);
    
    // 模态框关闭
    document.querySelector('.close').addEventListener('click', () => {
        document.getElementById('questionModal').style.display = 'none';
    });
    
    window.addEventListener('click', (e) => {
        const modal = document.getElementById('questionModal');
        if (e.target === modal) {
            modal.style.display = 'none';
        }
    });
}

// 登录处理
async function handleLogin(e) {
    e.preventDefault();
    const username = document.getElementById('loginUsername').value.trim();
    const password = document.getElementById('loginPassword').value;
    
    if (!username || !password) {
        alert('请输入用户名和密码');
        return;
    }
    
    // 显示加载状态
    const submitBtn = e.target.querySelector('button[type="submit"]');
    const originalText = submitBtn.textContent;
    submitBtn.disabled = true;
    submitBtn.textContent = '登录中...';
    
    try {
        console.log('正在登录，用户名:', username);
        console.log('API地址:', `${API_BASE_URL}/login`);
        
        const response = await fetch(`${API_BASE_URL}/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ username, password })
        });
        
        console.log('登录响应状态:', response.status);
        
        let data;
        try {
            data = await response.json();
        } catch (parseError) {
            console.error('解析响应失败:', parseError);
            alert('服务器响应格式错误，请检查后端服务是否正常运行');
            submitBtn.disabled = false;
            submitBtn.textContent = originalText;
            return;
        }
        
        console.log('登录响应数据:', data);
        
        if (response.ok) {
            // 确保token存在
            if (!data.access_token) {
                alert('登录失败：未收到token');
                submitBtn.disabled = false;
                submitBtn.textContent = originalText;
                return;
            }
            
            localStorage.setItem('token', data.access_token);
            localStorage.setItem('user', JSON.stringify(data.user));
            currentUser = data.user;
            
            console.log('登录成功，token已保存:', data.access_token.substring(0, 20) + '...');
            
            if (data.user.role !== 'student') {
                alert('请使用学生账号登录');
                localStorage.removeItem('token');
                localStorage.removeItem('user');
                submitBtn.disabled = false;
                submitBtn.textContent = originalText;
                return;
            }
            
            showMainSection();
            initWebSocket();
            showNotification('登录成功');
        } else {
            const errorMsg = data.error || data.msg || '登录失败';
            alert(errorMsg);
            console.error('登录失败:', {
                status: response.status,
                data: data
            });
        }
    } catch (error) {
        console.error('登录错误:', error);
        if (error.name === 'TypeError' && error.message.includes('fetch')) {
            alert('无法连接到服务器，请检查：\n1. 后端服务是否运行在 http://localhost:5001\n2. 网络连接是否正常');
        } else {
            alert('登录失败：' + error.message);
        }
    } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = originalText;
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
                role: 'student',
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
        const token = localStorage.getItem('token');
        if (!token) {
            console.error('未找到token，无法加载分类');
            return;
        }
        
        const response = await fetch(`${API_BASE_URL}/categories`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (response.ok) {
            categories = await response.json();
            console.log('加载到的分类:', categories);
            
            const select = document.getElementById('questionCategory');
            if (!select) {
                console.error('找不到questionCategory元素');
                return;
            }
            
            select.innerHTML = '<option value="">请选择分类</option>';
            
            if (categories && categories.length > 0) {
                categories.forEach(cat => {
                    const option = document.createElement('option');
                    option.value = cat.id;
                    option.textContent = cat.name;
                    select.appendChild(option);
                });
                console.log('分类已加载到下拉列表，共', categories.length, '个');
            } else {
                console.warn('分类列表为空');
                showNotification('警告：未找到分类数据，请联系管理员', 'warning');
            }
        } else {
            // 尝试获取错误信息
            let errorData;
            try {
                errorData = await response.json();
            } catch (e) {
                errorData = { error: response.statusText || '未知错误' };
            }
            
            console.error('加载分类失败:', {
                status: response.status,
                statusText: response.statusText,
                error: errorData,
                url: `${API_BASE_URL}/categories`,
                token: token ? token.substring(0, 20) + '...' : '无token'
            });
            
            // 如果是401未授权或422token无效，提示重新登录
            if (response.status === 401 || response.status === 422) {
                const errorMsg = errorData.msg || errorData.error || 'Token无效或已过期';
                showNotification(errorMsg + '，请重新登录', 'error');
                console.error('Token验证失败，清除token并重新登录');
                // 清除token并返回登录页
                localStorage.removeItem('token');
                localStorage.removeItem('user');
                setTimeout(() => {
                    window.location.reload();
                }, 2000);
            } else {
                showNotification('加载分类失败: ' + (errorData.msg || errorData.error || response.statusText), 'error');
            }
        }
    } catch (error) {
        console.error('加载分类错误:', error);
        showNotification('加载分类失败，请检查网络连接', 'error');
    }
}

// 提交问题
async function handleSubmitQuestion(e) {
    e.preventDefault();
    
    const categoryId = parseInt(document.getElementById('questionCategory').value);
    const content = document.getElementById('questionContent').value.trim();
    
    // 前端验证
    const contentError = document.getElementById('contentError');
    if (!categoryId) {
        alert('请选择问题分类');
        return;
    }
    
    if (!content) {
        contentError.textContent = '问题内容不能为空';
        return;
    }
    
    if (content.length < 10) {
        contentError.textContent = '问题内容至少需要10个字符';
        return;
    }
    
    if (content.length > 2000) {
        contentError.textContent = '问题内容不能超过2000个字符';
        return;
    }
    
    contentError.textContent = '';
    
    try {
        const token = localStorage.getItem('token');
        const response = await fetch(`${API_BASE_URL}/questions`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({
                category_id: categoryId,
                content: content
            })
        });
        
        let data;
        try {
            data = await response.json();
        } catch (parseError) {
            console.error('解析响应失败:', parseError);
            alert('服务器响应格式错误，请检查后端服务');
            return;
        }
        
        if (response.ok) {
            showNotification('问题提交成功');
            document.getElementById('questionForm').reset();
            await loadQuestions();
        } else {
            const errorMsg = data.error || data.detail || data.msg || '提交失败';
            alert(errorMsg);
            console.error('提交失败:', {
                status: response.status,
                data: data
            });
        }
    } catch (error) {
        console.error('提交问题错误:', error);
        if (error.name === 'TypeError' && error.message.includes('fetch')) {
            alert('无法连接到服务器，请检查：\n1. 后端服务是否运行在 http://localhost:5001\n2. 网络连接是否正常');
        } else {
            alert('提交失败：' + error.message);
        }
    }
}

// 加载问题列表
async function loadQuestions() {
    try {
        const token = localStorage.getItem('token');
        const response = await fetch(`${API_BASE_URL}/questions`, {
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
            <div class="question-preview">${q.content.substring(0, 100)}${q.content.length > 100 ? '...' : ''}</div>
        </div>
    `).join('');
}

// 显示问题详情
async function showQuestionDetail(questionId) {
    try {
        const token = localStorage.getItem('token');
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
        <h3 style="margin-top: 30px; margin-bottom: 15px;">教师回复</h3>
        ${repliesHtml}
    `;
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
    const token = localStorage.getItem('token');
    
    socket = io('http://localhost:5001', {
        auth: { token: token },
        transports: ['websocket', 'polling']
    });
    
    socket.on('connect', () => {
        console.log('WebSocket连接成功');
    });
    
    socket.on('connected', (data) => {
        console.log('WebSocket已连接:', data);
    });
    
    socket.on('new_reply', (data) => {
        showNotification('收到新的教师回复！');
        loadQuestions();
        // 如果当前正在查看该问题，刷新详情
        const modal = document.getElementById('questionModal');
        if (modal.style.display !== 'none') {
            showQuestionDetail(data.question_id);
        }
    });
    
    socket.on('error', (data) => {
        console.error('WebSocket错误:', data);
    });
}

// 退出登录
function handleLogout() {
    if (socket) {
        socket.disconnect();
    }
    localStorage.removeItem('token');
    localStorage.removeItem('user');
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

