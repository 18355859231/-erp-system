// 用户相关API
const AuthorAPI = {
    // 获取用户列表
    listAuthors(limit = 1000) {
        return axios.get('/api/authors', { params: { limit } });
    },
    
    // 获取用户详情
    getAuthor(id) {
        return axios.get(`/api/authors/${id}`);
    },
    
    // 删除用户（仅管理员）
    deleteAuthor(id) {
        return axios.delete(`/api/authors/${id}`);
    }
};

// 检查当前用户是否为管理员
function isAdmin() {
    const username = localStorage.getItem('username');
    return username === 'admin';
}

// 页面加载时加载用户列表
document.addEventListener('DOMContentLoaded', function() {
    // 检查是否为管理员，显示/隐藏管理功能
    if (isAdmin()) {
        document.getElementById('adminControls').style.display = 'block';
    } else {
        // 非管理员隐藏操作列
        const operationHeader = document.getElementById('operationHeader');
        if (operationHeader) {
            operationHeader.style.display = 'none';
        }
    }
    
    loadAuthors();
});

// 加载用户列表
function loadAuthors() {
    const tbody = document.getElementById('authorsTable');
    tbody.innerHTML = `
        <tr>
            <td colspan="5" class="text-center">
                <div class="spinner-border text-primary" role="status">
                    <span class="visually-hidden">加载中...</span>
                </div>
            </td>
        </tr>
    `;
    
    const isAdminUser = isAdmin();
    
    AuthorAPI.listAuthors()
        .then(response => {
            if (response.data.code === 200) {
                const authors = response.data.data;
                
                if (authors.length === 0) {
                    tbody.innerHTML = `
                        <tr>
                            <td colspan="5" class="text-center text-muted py-4">
                                <i class="bi bi-inbox" style="font-size: 2rem;"></i>
                                <p class="mt-2">暂无用户数据</p>
                            </td>
                        </tr>
                    `;
                    return;
                }
                
                tbody.innerHTML = '';
                authors.forEach(author => {
                    const row = document.createElement('tr');
                    
                    // 根据是否为管理员决定是否显示操作列
                    const operationCell = isAdminUser ? `
                        <td>
                            <button class="btn btn-sm btn-info" onclick="viewAuthor(${author.id})">
                                <i class="bi bi-eye"></i> 查看
                            </button>
                            ${author.username !== 'admin' ? `
                            <button class="btn btn-sm btn-danger" onclick="deleteAuthor(${author.id}, '${author.username}')">
                                <i class="bi bi-trash"></i> 删除
                            </button>
                            ` : ''}
                        </td>
                    ` : '';
                    
                    row.innerHTML = `
                        <td>${author.id}</td>
                        <td>${author.username || '-'}</td>
                        <td>${author.nickname || '-'}</td>
                        <td>${author.email || '-'}</td>
                        ${operationCell}
                    `;
                    tbody.appendChild(row);
                });
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('加载用户列表失败:', error);
            tbody.innerHTML = `
                <tr>
                    <td colspan="5" class="text-center text-danger">
                        加载失败，请刷新页面重试
                    </td>
                </tr>
            `;
        });
}

// 查看用户详情
function viewAuthor(authorId) {
    AuthorAPI.getAuthor(authorId)
        .then(response => {
            if (response.data.code === 200) {
                const author = response.data.data;
                
                // 填充用户信息
                document.getElementById('detailAuthorId').textContent = author.id;
                document.getElementById('detailUsername').textContent = author.username || '-';
                document.getElementById('detailNickname').textContent = author.nickname || '-';
                document.getElementById('detailEmail').textContent = author.email || '-';
                
                // 显示模态框
                new bootstrap.Modal(document.getElementById('authorDetailModal')).show();
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('获取用户详情失败:', error);
            Utils.showError('获取用户详情失败');
        });
}

// 删除用户（仅管理员）
function deleteAuthor(authorId, username) {
    if (!isAdmin()) {
        Utils.showError('只有管理员可以删除用户');
        return;
    }
    
    if (!confirm(`确定要删除用户 "${username}" 吗？此操作不可恢复！`)) {
        return;
    }
    
    AuthorAPI.deleteAuthor(authorId)
        .then(response => {
            if (response.data.code === 200) {
                Utils.showSuccess('删除成功');
                loadAuthors(); // 重新加载列表
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('删除用户失败:', error);
            Utils.showError('删除用户失败');
        });
}
