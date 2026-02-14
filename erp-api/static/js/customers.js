// 客户相关API
const CustomerAPI = {
    // 创建客户
    createCustomer(data) {
        return axios.post('/api/customers', data);
    },
    
    // 获取客户列表
    listCustomers(limit = 50, offset = 0) {
        return axios.get('/api/customers', { params: { limit, offset } });
    },
    
    // 获取客户详情
    getCustomer(id) {
        return axios.get(`/api/customers/${id}`);
    },
    
    // 更新客户
    updateCustomer(id, data) {
        return axios.put(`/api/customers/${id}`, data);
    },
    
    // 删除客户
    deleteCustomer(id) {
        return axios.delete(`/api/customers/${id}`);
    },
    
    // 搜索客户
    searchCustomers(params) {
        return axios.get('/api/customers/search', { params });
    }
};

// 全局变量
let currentPage = 1;
let pageSize = 50;
let totalCustomers = 0;
let currentEditingCustomerId = null;

// 页面加载
document.addEventListener('DOMContentLoaded', function() {
    if (document.getElementById('customersTable')) {
        loadCustomers();
    }
    
    // 保存客户按钮
    document.getElementById('saveCustomerBtn')?.addEventListener('click', saveCustomer);
    
    // 更新客户按钮
    document.getElementById('updateCustomerBtn')?.addEventListener('click', updateCustomer);
    
    // 搜索按钮
    document.getElementById('searchCustomerBtn')?.addEventListener('click', searchCustomers);
    
    // 清空搜索
    document.getElementById('clearCustomerSearchBtn')?.addEventListener('click', function() {
        document.getElementById('searchKeyword').value = '';
        document.getElementById('searchPhone').value = '';
        document.getElementById('searchProvince').value = '';
        currentPage = 1;
        loadCustomers();
    });
});

// 加载客户列表
function loadCustomers(page = 1) {
    currentPage = page;
    const offset = (page - 1) * pageSize;
    
    const tbody = document.getElementById('customersTable');
    if (!tbody) return;
    
    tbody.innerHTML = `
        <tr>
            <td colspan="7" class="text-center">
                <div class="spinner-border text-primary" role="status">
                    <span class="visually-hidden">加载中...</span>
                </div>
            </td>
        </tr>
    `;
    
    CustomerAPI.listCustomers(pageSize, offset)
        .then(response => {
            if (response.data.code === 200) {
                const result = response.data.data;
                const customers = result.data || result;
                totalCustomers = result.total || customers.length;
                
                if (customers.length === 0) {
                    tbody.innerHTML = `
                        <tr>
                            <td colspan="7" class="text-center text-muted py-4">
                                <i class="bi bi-inbox" style="font-size: 2rem;"></i>
                                <p class="mt-2">暂无客户数据</p>
                                <button class="btn btn-sm btn-primary" data-bs-toggle="modal" data-bs-target="#addCustomerModal">
                                    添加第一个客户
                                </button>
                            </td>
                        </tr>
                    `;
                    updateCustomerPagination(0);
                    return;
                }
                
                tbody.innerHTML = '';
                customers.forEach(customer => {
                    const row = document.createElement('tr');
                    row.innerHTML = `
                        <td>${customer.id}</td>
                        <td>${customer.name}</td>
                        <td>${customer.contact}</td>
                        <td>${customer.phone}</td>
                        <td>${customer.province || ''} ${customer.city || ''}</td>
                        <td>${customer.address || '-'}</td>
                        <td>
                            <button class="btn btn-sm btn-info me-1" onclick="viewCustomer(${customer.id})" title="查看">
                                <i class="bi bi-eye"></i>
                            </button>
                            <button class="btn btn-sm btn-warning me-1" onclick="editCustomer(${customer.id})" title="编辑">
                                <i class="bi bi-pencil"></i>
                            </button>
                            <button class="btn btn-sm btn-danger" onclick="confirmDeleteCustomer(${customer.id})" title="删除">
                                <i class="bi bi-trash"></i>
                            </button>
                        </td>
                    `;
                    tbody.appendChild(row);
                });
                
                updateCustomerPagination(customers.length);
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('加载客户列表失败:', error);
            tbody.innerHTML = `
                <tr>
                    <td colspan="7" class="text-center text-danger">
                        加载失败，请刷新页面重试
                    </td>
                </tr>
            `;
        });
}

// 保存客户
function saveCustomer() {
    const customerData = {
        name: document.getElementById('customerName').value,
        contact: document.getElementById('customerContact').value,
        phone: document.getElementById('customerPhone').value,
        province: document.getElementById('customerProvince').value,
        city: document.getElementById('customerCity').value,
        address: document.getElementById('customerAddress').value,
        region: document.getElementById('customerRegion').value
    };
    
    // 验证必填字段
    if (!customerData.name || !customerData.contact || !customerData.phone) {
        Utils.showError('请填写公司名称、联系人和电话');
        return;
    }
    
    const saveBtn = document.getElementById('saveCustomerBtn');
    Utils.showLoading(saveBtn);
    
    CustomerAPI.createCustomer(customerData)
        .then(response => {
            if (response.data.code === 201) {
                Utils.showSuccess('客户创建成功！客户ID: ' + response.data.data.id);
                
                const modal = bootstrap.Modal.getInstance(document.getElementById('addCustomerModal'));
                modal.hide();
                
                document.getElementById('addCustomerForm').reset();
                loadCustomers(currentPage);
            } else {
                Utils.showError(response.data.message);
            }
            Utils.hideLoading(saveBtn);
        })
        .catch(error => {
            console.error('创建客户失败:', error);
            Utils.showError('创建客户失败，请先登录');
            Utils.hideLoading(saveBtn);
        });
}

// 编辑客户
function editCustomer(customerId) {
    currentEditingCustomerId = customerId;
    
    CustomerAPI.getCustomer(customerId)
        .then(response => {
            if (response.data.code === 200) {
                const customer = response.data.data;
                
                document.getElementById('editCustomerId').value = customer.id;
                document.getElementById('editCustomerName').value = customer.name || '';
                document.getElementById('editCustomerContact').value = customer.contact || '';
                document.getElementById('editCustomerPhone').value = customer.phone || '';
                document.getElementById('editCustomerProvince').value = customer.province || '';
                document.getElementById('editCustomerCity').value = customer.city || '';
                document.getElementById('editCustomerAddress').value = customer.address || '';
                document.getElementById('editCustomerRegion').value = customer.region || '';
                
                new bootstrap.Modal(document.getElementById('editCustomerModal')).show();
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('获取客户详情失败:', error);
            Utils.showError('获取客户详情失败');
        });
}

// 更新客户
function updateCustomer() {
    if (!currentEditingCustomerId) {
        Utils.showError('客户ID无效');
        return;
    }
    
    const customerData = {
        name: document.getElementById('editCustomerName').value,
        contact: document.getElementById('editCustomerContact').value,
        phone: document.getElementById('editCustomerPhone').value,
        province: document.getElementById('editCustomerProvince').value,
        city: document.getElementById('editCustomerCity').value,
        address: document.getElementById('editCustomerAddress').value,
        region: document.getElementById('editCustomerRegion').value
    };
    
    if (!customerData.name || !customerData.contact || !customerData.phone) {
        Utils.showError('请填写公司名称、联系人和电话');
        return;
    }
    
    const updateBtn = document.getElementById('updateCustomerBtn');
    Utils.showLoading(updateBtn);
    
    CustomerAPI.updateCustomer(currentEditingCustomerId, customerData)
        .then(response => {
            if (response.data.code === 200) {
                Utils.showSuccess('客户更新成功！');
                
                const modal = bootstrap.Modal.getInstance(document.getElementById('editCustomerModal'));
                modal.hide();
                
                loadCustomers(currentPage);
                currentEditingCustomerId = null;
            } else {
                Utils.showError(response.data.message);
            }
            Utils.hideLoading(updateBtn);
        })
        .catch(error => {
            console.error('更新客户失败:', error);
            Utils.showError(error.response?.data?.message || '更新客户失败');
            Utils.hideLoading(updateBtn);
        });
}

// 确认删除客户
function confirmDeleteCustomer(customerId) {
    if (confirm('确定要删除这个客户吗？如果客户有关联订单，将无法删除。')) {
        deleteCustomer(customerId);
    }
}

// 删除客户
function deleteCustomer(customerId) {
    CustomerAPI.deleteCustomer(customerId)
        .then(response => {
            if (response.data.code === 200) {
                Utils.showSuccess('客户删除成功！');
                loadCustomers(currentPage);
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('删除客户失败:', error);
            const message = error.response?.data?.message || '删除客户失败';
            Utils.showError(message);
        });
}

// 查看客户详情
function viewCustomer(customerId) {
    CustomerAPI.getCustomer(customerId)
        .then(response => {
            if (response.data.code === 200) {
                const customer = response.data.data;
                
                document.getElementById('detailCustomerId').textContent = customer.id;
                document.getElementById('detailCustomerName').textContent = customer.name;
                document.getElementById('detailContact').textContent = customer.contact;
                document.getElementById('detailPhone').textContent = customer.phone;
                document.getElementById('detailProvince').textContent = customer.province || '-';
                document.getElementById('detailCity').textContent = customer.city || '-';
                document.getElementById('detailAddress').textContent = customer.address || '-';
                document.getElementById('detailRegion').textContent = customer.region || '-';
                
                new bootstrap.Modal(document.getElementById('customerDetailModal')).show();
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('获取客户详情失败:', error);
            Utils.showError('获取客户详情失败');
        });
}

// 搜索客户
function searchCustomers() {
    const keyword = document.getElementById('searchKeyword')?.value.trim();
    const phone = document.getElementById('searchPhone')?.value.trim();
    const province = document.getElementById('searchProvince')?.value;
    
    const params = {
        limit: pageSize,
        offset: 0
    };
    
    if (keyword) params.keyword = keyword;
    if (phone) params.phone = phone;
    if (province) params.province = province;
    
    const tbody = document.getElementById('customersTable');
    if (!tbody) return;
    
    tbody.innerHTML = `
        <tr>
            <td colspan="7" class="text-center">
                <div class="spinner-border text-primary" role="status">
                    <span class="visually-hidden">搜索中...</span>
                </div>
            </td>
        </tr>
    `;
    
    CustomerAPI.searchCustomers(params)
        .then(response => {
            if (response.data.code === 200) {
                const result = response.data.data;
                const customers = result.data || result;
                
                if (customers.length === 0) {
                    tbody.innerHTML = `
                        <tr>
                            <td colspan="7" class="text-center text-muted py-4">
                                <i class="bi bi-search" style="font-size: 2rem;"></i>
                                <p class="mt-2">未找到匹配的客户</p>
                            </td>
                        </tr>
                    `;
                    return;
                }
                
                tbody.innerHTML = '';
                customers.forEach(customer => {
                    const row = document.createElement('tr');
                    row.innerHTML = `
                        <td>${customer.id}</td>
                        <td>${customer.name}</td>
                        <td>${customer.contact}</td>
                        <td>${customer.phone}</td>
                        <td>${customer.province || ''} ${customer.city || ''}</td>
                        <td>${customer.address || '-'}</td>
                        <td>
                            <button class="btn btn-sm btn-info me-1" onclick="viewCustomer(${customer.id})" title="查看">
                                <i class="bi bi-eye"></i>
                            </button>
                            <button class="btn btn-sm btn-warning me-1" onclick="editCustomer(${customer.id})" title="编辑">
                                <i class="bi bi-pencil"></i>
                            </button>
                            <button class="btn btn-sm btn-danger" onclick="confirmDeleteCustomer(${customer.id})" title="删除">
                                <i class="bi bi-trash"></i>
                            </button>
                        </td>
                    `;
                    tbody.appendChild(row);
                });
                
                if (result.total !== undefined) {
                    Utils.showSuccess(`找到 ${result.total} 个匹配的客户`);
                }
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('搜索客户失败:', error);
            tbody.innerHTML = `
                <tr>
                    <td colspan="7" class="text-center text-danger">
                        搜索失败，请重试
                    </td>
                </tr>
            `;
        });
}

// 更新分页信息
function updateCustomerPagination(itemCount) {
    const totalPages = Math.ceil(totalCustomers / pageSize);
    
    // 更新分页信息文本
    const paginationInfo = document.getElementById('customerPaginationInfo');
    if (paginationInfo) {
        if (totalCustomers > 0) {
            const start = (currentPage - 1) * pageSize + 1;
            const end = Math.min(start + itemCount - 1, totalCustomers);
            paginationInfo.textContent = `显示 ${start}-${end} 条，共 ${totalCustomers} 条`;
        } else {
            paginationInfo.textContent = '暂无数据';
        }
    }
    
    // 更新分页按钮
    const paginationContainer = document.getElementById('customerPaginationContainer');
    if (paginationContainer) {
        let paginationHTML = '<nav><ul class="pagination justify-content-center mb-0">';
        
        // 上一页按钮
        paginationHTML += `
            <li class="page-item ${currentPage === 1 ? 'disabled' : ''}">
                <a class="page-link" href="#" onclick="loadCustomers(${currentPage - 1}); return false;">
                    <i class="bi bi-chevron-left"></i> 上一页
                </a>
            </li>
        `;
        
        // 页码按钮
        const maxVisiblePages = 5;
        let startPage = Math.max(1, currentPage - Math.floor(maxVisiblePages / 2));
        let endPage = Math.min(totalPages, startPage + maxVisiblePages - 1);
        
        if (endPage - startPage < maxVisiblePages - 1) {
            startPage = Math.max(1, endPage - maxVisiblePages + 1);
        }
        
        // 第一页
        if (startPage > 1) {
            paginationHTML += `
                <li class="page-item">
                    <a class="page-link" href="#" onclick="loadCustomers(1); return false;">1</a>
                </li>
            `;
            if (startPage > 2) {
                paginationHTML += '<li class="page-item disabled"><span class="page-link">...</span></li>';
            }
        }
        
        // 中间页码
        for (let i = startPage; i <= endPage; i++) {
            paginationHTML += `
                <li class="page-item ${i === currentPage ? 'active' : ''}">
                    <a class="page-link" href="#" onclick="loadCustomers(${i}); return false;">${i}</a>
                </li>
            `;
        }
        
        // 最后一页
        if (endPage < totalPages) {
            if (endPage < totalPages - 1) {
                paginationHTML += '<li class="page-item disabled"><span class="page-link">...</span></li>';
            }
            paginationHTML += `
                <li class="page-item">
                    <a class="page-link" href="#" onclick="loadCustomers(${totalPages}); return false;">${totalPages}</a>
                </li>
            `;
        }
        
        // 下一页按钮
        paginationHTML += `
            <li class="page-item ${currentPage === totalPages || totalPages === 0 ? 'disabled' : ''}">
                <a class="page-link" href="#" onclick="loadCustomers(${currentPage + 1}); return false;">
                    下一页 <i class="bi bi-chevron-right"></i>
                </a>
            </li>
        `;
        
        paginationHTML += '</ul></nav>';
        paginationContainer.innerHTML = paginationHTML;
    }
}
