// API配置
const API_BASE_URL = 'http://localhost:5000';

// 配置axios
axios.defaults.baseURL = API_BASE_URL;
axios.defaults.headers.common['Content-Type'] = 'application/json';

// 请求拦截器 - 自动添加Token
axios.interceptors.request.use(
    config => {
        const token = localStorage.getItem('access_token');
        if (token) {
            config.headers['Authorization'] = `Bearer ${token}`;
        }
        return config;
    },
    error => {
        return Promise.reject(error);
    }
);

// 响应拦截器 - 处理Token过期
axios.interceptors.response.use(
    response => {
        return response;
    },
    error => {
        if (error.response && error.response.status === 401) {
            // Token过期，清除并跳转登录页
            localStorage.clear();
            alert('登录已过期，请重新登录');
            window.location.href = '/';
        }
        return Promise.reject(error);
    }
);

// 工具函数
const Utils = {
    // 格式化日期
    formatDate(dateString) {
        if (!dateString) return '-';
        const date = new Date(dateString);
        return date.toLocaleDateString('zh-CN');
    },
    
    // 格式化日期时间
    formatDateTime(dateString) {
        if (!dateString) return '-';
        const date = new Date(dateString);
        return date.toLocaleString('zh-CN');
    },
    
    // 格式化金额
    formatMoney(amount) {
        if (amount === null || amount === undefined) return '¥0.00';
        return '¥' + parseFloat(amount).toFixed(2);
    },
    
    // 显示加载状态
    showLoading(element) {
        element.disabled = true;
        element.dataset.originalText = element.textContent;
        element.innerHTML = '<span class="loading"></span> 加载中...';
    },
    
    // 隐藏加载状态
    hideLoading(element) {
        element.disabled = false;
        element.textContent = element.dataset.originalText;
    },
    
    // 显示成功消息
    showSuccess(message) {
        alert(message);
    },
    
    // 显示错误消息
    showError(message) {
        alert('错误: ' + message);
    }
};
