// 认证相关API
const AuthAPI = {
    // 用户登录
    login(username, password) {
        return axios.post('/api/auth/login', { username, password });
    },
    
    // 用户登出
    logout() {
        return axios.post('/api/auth/logout');
    },
    
    // 刷新Token
    refresh() {
        return axios.post('/api/auth/refresh');
    }
};

// 登录表单处理
if (document.getElementById('loginForm')) {
    document.getElementById('loginForm').addEventListener('submit', function(e) {
        e.preventDefault();
        
        const username = document.getElementById('username').value;
        const password = document.getElementById('password').value;
        
        if (!username || !password) {
            Utils.showError('请输入用户名和密码');
            return;
        }
        
        const loginBtn = document.getElementById('loginBtn');
        Utils.showLoading(loginBtn);
        
        AuthAPI.login(username, password)
            .then(response => {
                if (response.data.code === 200) {
                    // 存储Token到LocalStorage
                    localStorage.setItem('access_token', response.data.data.access_token);
                    localStorage.setItem('refresh_token', response.data.data.refresh_token);
                    localStorage.setItem('username', username);
                    
                    // 直接跳转到主页，不显示提示
                    window.location.href = '/dashboard';
                } else {
                    Utils.showError(response.data.message);
                    Utils.hideLoading(loginBtn);
                }
            })
            .catch(error => {
                console.error('登录失败:', error);
                Utils.showError('登录失败，请检查用户名和密码');
                Utils.hideLoading(loginBtn);
            });
    });
}

// 用户登出
function logout() {
    if (!confirm('确定要退出登录吗？')) {
        return;
    }
    
    AuthAPI.logout()
        .then(response => {
            // 清除本地Token
            localStorage.removeItem('access_token');
            localStorage.removeItem('refresh_token');
            localStorage.removeItem('username');
            
            Utils.showSuccess('已退出登录');
            
            // 跳转到登录页
            setTimeout(() => {
                window.location.href = '/';
            }, 500);
        })
        .catch(error => {
            console.error('登出失败:', error);
            // 即使登出失败，也清除本地Token
            localStorage.clear();
            window.location.href = '/';
        });
}

// 检查登录状态
function checkLoginStatus() {
    const token = localStorage.getItem('access_token');
    const username = localStorage.getItem('username');
    
    // 如果在登录页面，已登录则跳转到主页
    if (window.location.pathname.endsWith('index.html') || window.location.pathname === '/') {
        if (token && username) {
            window.location.href = '/dashboard';
        }
        return;
    }
    
    // 其他页面需要登录
    if (token && username) {
        // 已登录，显示用户信息
        const usernameDisplay = document.getElementById('usernameDisplay');
        if (usernameDisplay) {
            usernameDisplay.textContent = username;
        }
    } else {
        // 未登录，跳转到登录页
        window.location.href = '/';
    }
}

// 页面加载时检查登录状态
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', checkLoginStatus);
} else {
    checkLoginStatus();
}
