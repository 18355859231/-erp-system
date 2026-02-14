// 供应商相关API
const SupplierAPI = {
    // 创建供应商
    createSupplier(data) {
        return axios.post('/api/suppliers', data);
    },
    
    // 获取供应商列表
    listSuppliers(limit = 1000, offset = 0) {
        return axios.get('/api/suppliers', { params: { limit, offset } });
    },
    
    // 获取供应商详情
    getSupplier(id) {
        return axios.get(`/api/suppliers/${id}`);
    },
    
    // 更新供应商
    updateSupplier(id, data) {
        return axios.put(`/api/suppliers/${id}`, data);
    },
    
    // 删除供应商
    deleteSupplier(id) {
        return axios.delete(`/api/suppliers/${id}`);
    }
};

// 全局变量
let currentPage = 1;
let pageSize = 50;
let totalSuppliers = 0;
let currentEditingSupplierId = null;

// 页面加载时加载供应商列表
document.addEventListener('DOMContentLoaded', function() {
    loadSuppliers();
    
    // 保存供应商按钮
    document.getElementById('saveSupplierBtn')?.addEventListener('click', saveSupplier);
    
    // 更新供应商按钮
    document.getElementById('updateSupplierBtn')?.addEventListener('click', updateSupplier);
});

// 加载供应商列表
function loadSuppliers(page = 1) {
    currentPage = page;
    const offset = (page - 1) * pageSize;
    
    const tbody = document.getElementById('suppliersTable');
    tbody.innerHTML = `
        <tr>
            <td colspan="6" class="text-center">
                <div class="spinner-border text-primary" role="status">
                    <span class="visually-hidden">加载中...</span>
                </div>
            </td>
        </tr>
    `;
    
    SupplierAPI.listSuppliers(pageSize, offset)
        .then(response => {
            if (response.data.code === 200) {
                const result = response.data.data;
                const suppliers = result.data || result;
                totalSuppliers = result.total || suppliers.length;
                
                if (suppliers.length === 0) {
                    tbody.innerHTML = `
                        <tr>
                            <td colspan="6" class="text-center text-muted py-4">
                                <i class="bi bi-inbox" style="font-size: 2rem;"></i>
                                <p class="mt-2">暂无供应商数据</p>
                            </td>
                        </tr>
                    `;
                    updateSupplierPagination(0);
                    return;
                }
                
                tbody.innerHTML = '';
                suppliers.forEach(supplier => {
                    const row = document.createElement('tr');
                    row.innerHTML = `
                        <td>${supplier.id}</td>
                        <td>${supplier.name || '-'}</td>
                        <td>${supplier.contact || '-'}</td>
                        <td>${supplier.phone || '-'}</td>
                        <td>${supplier.address || '-'}</td>
                        <td>
                            <button class="btn btn-sm btn-info me-1" onclick="viewSupplier(${supplier.id})" title="查看">
                                <i class="bi bi-eye"></i>
                            </button>
                            <button class="btn btn-sm btn-warning me-1" onclick="editSupplier(${supplier.id})" title="编辑">
                                <i class="bi bi-pencil"></i>
                            </button>
                            <button class="btn btn-sm btn-danger" onclick="confirmDeleteSupplier(${supplier.id})" title="删除">
                                <i class="bi bi-trash"></i>
                            </button>
                        </td>
                    `;
                    tbody.appendChild(row);
                });
                
                updateSupplierPagination(suppliers.length);
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('加载供应商列表失败:', error);
            tbody.innerHTML = `
                <tr>
                    <td colspan="6" class="text-center text-danger">
                        加载失败，请刷新页面重试
                    </td>
                </tr>
            `;
        });
}

// 更新分页信息
function updateSupplierPagination(itemCount) {
    const totalPages = Math.ceil(totalSuppliers / pageSize);
    
    const paginationInfo = document.getElementById('supplierPaginationInfo');
    if (paginationInfo) {
        const start = (currentPage - 1) * pageSize + 1;
        const end = Math.min(start + itemCount - 1, totalSuppliers);
        paginationInfo.textContent = `显示 ${start}-${end} 条，共 ${totalSuppliers} 条`;
    }
    
    const paginationContainer = document.getElementById('supplierPaginationContainer');
    if (paginationContainer) {
        let paginationHTML = '<nav><ul class="pagination justify-content-center mb-0">';
        
        paginationHTML += `
            <li class="page-item ${currentPage === 1 ? 'disabled' : ''}">
                <a class="page-link" href="#" onclick="loadSuppliers(${currentPage - 1}); return false;">
                    <i class="bi bi-chevron-left"></i> 上一页
                </a>
            </li>
        `;
        
        const maxVisiblePages = 5;
        let startPage = Math.max(1, currentPage - Math.floor(maxVisiblePages / 2));
        let endPage = Math.min(totalPages, startPage + maxVisiblePages - 1);
        
        if (endPage - startPage < maxVisiblePages - 1) {
            startPage = Math.max(1, endPage - maxVisiblePages + 1);
        }
        
        if (startPage > 1) {
            paginationHTML += `
                <li class="page-item">
                    <a class="page-link" href="#" onclick="loadSuppliers(1); return false;">1</a>
                </li>
            `;
            if (startPage > 2) {
                paginationHTML += '<li class="page-item disabled"><span class="page-link">...</span></li>';
            }
        }
        
        for (let i = startPage; i <= endPage; i++) {
            paginationHTML += `
                <li class="page-item ${i === currentPage ? 'active' : ''}">
                    <a class="page-link" href="#" onclick="loadSuppliers(${i}); return false;">${i}</a>
                </li>
            `;
        }
        
        if (endPage < totalPages) {
            if (endPage < totalPages - 1) {
                paginationHTML += '<li class="page-item disabled"><span class="page-link">...</span></li>';
            }
            paginationHTML += `
                <li class="page-item">
                    <a class="page-link" href="#" onclick="loadSuppliers(${totalPages}); return false;">${totalPages}</a>
                </li>
            `;
        }
        
        paginationHTML += `
            <li class="page-item ${currentPage === totalPages || totalPages === 0 ? 'disabled' : ''}">
                <a class="page-link" href="#" onclick="loadSuppliers(${currentPage + 1}); return false;">
                    下一页 <i class="bi bi-chevron-right"></i>
                </a>
            </li>
        `;
        
        paginationHTML += '</ul></nav>';
        paginationContainer.innerHTML = paginationHTML;
    }
}

// 查看供应商详情
function viewSupplier(supplierId) {
    SupplierAPI.getSupplier(supplierId)
        .then(response => {
            if (response.data.code === 200) {
                const supplier = response.data.data;
                
                // 填充供应商基本信息
                document.getElementById('detailSupplierId').textContent = supplier.id;
                document.getElementById('detailSupplierName').textContent = supplier.name || '-';
                document.getElementById('detailContact').textContent = supplier.contact || '-';
                document.getElementById('detailPhone').textContent = supplier.phone || '-';
                
                // 填充地址信息
                document.getElementById('detailAddress').textContent = supplier.address || '-';
                document.getElementById('detailProvince').textContent = supplier.province || '-';
                document.getElementById('detailCity').textContent = supplier.city || '-';
                document.getElementById('detailRegion').textContent = supplier.region || '-';
                
                // 显示模态框
                new bootstrap.Modal(document.getElementById('supplierDetailModal')).show();
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('获取供应商详情失败:', error);
            Utils.showError('获取供应商详情失败');
        });
}

// 保存供应商
function saveSupplier() {
    const supplierData = {
        name: document.getElementById('supplierName').value,
        contact: document.getElementById('supplierContact').value,
        phone: document.getElementById('supplierPhone').value,
        address: document.getElementById('supplierAddress').value
    };
    
    // 验证必填字段
    if (!supplierData.name || !supplierData.contact || !supplierData.phone) {
        Utils.showError('请填写供应商名称、联系人和电话');
        return;
    }
    
    const saveBtn = document.getElementById('saveSupplierBtn');
    Utils.showLoading(saveBtn);
    
    SupplierAPI.createSupplier(supplierData)
        .then(response => {
            if (response.data.code === 201) {
                Utils.showSuccess('供应商创建成功！供应商ID: ' + response.data.data.id);
                
                const modal = bootstrap.Modal.getInstance(document.getElementById('addSupplierModal'));
                modal.hide();
                
                document.getElementById('addSupplierForm').reset();
                loadSuppliers(currentPage);
            } else {
                Utils.showError(response.data.message);
            }
            Utils.hideLoading(saveBtn);
        })
        .catch(error => {
            console.error('创建供应商失败:', error);
            Utils.showError('创建供应商失败，请先登录');
            Utils.hideLoading(saveBtn);
        });
}

// 编辑供应商
function editSupplier(supplierId) {
    currentEditingSupplierId = supplierId;
    
    SupplierAPI.getSupplier(supplierId)
        .then(response => {
            if (response.data.code === 200) {
                const supplier = response.data.data;
                
                document.getElementById('editSupplierId').value = supplier.id;
                document.getElementById('editSupplierName').value = supplier.name || '';
                document.getElementById('editSupplierContact').value = supplier.contact || '';
                document.getElementById('editSupplierPhone').value = supplier.phone || '';
                document.getElementById('editSupplierAddress').value = supplier.address || '';
                
                new bootstrap.Modal(document.getElementById('editSupplierModal')).show();
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('获取供应商详情失败:', error);
            Utils.showError('获取供应商详情失败');
        });
}

// 更新供应商
function updateSupplier() {
    if (!currentEditingSupplierId) {
        Utils.showError('供应商ID无效');
        return;
    }
    
    const supplierData = {
        name: document.getElementById('editSupplierName').value,
        contact: document.getElementById('editSupplierContact').value,
        phone: document.getElementById('editSupplierPhone').value,
        address: document.getElementById('editSupplierAddress').value
    };
    
    if (!supplierData.name) {
        Utils.showError('请填写供应商名称');
        return;
    }
    
    const updateBtn = document.getElementById('updateSupplierBtn');
    Utils.showLoading(updateBtn);
    
    SupplierAPI.updateSupplier(currentEditingSupplierId, supplierData)
        .then(response => {
            if (response.data.code === 200) {
                Utils.showSuccess('供应商更新成功！');
                
                const modal = bootstrap.Modal.getInstance(document.getElementById('editSupplierModal'));
                modal.hide();
                
                loadSuppliers(currentPage);
                currentEditingSupplierId = null;
            } else {
                Utils.showError(response.data.message);
            }
            Utils.hideLoading(updateBtn);
        })
        .catch(error => {
            console.error('更新供应商失败:', error);
            Utils.showError(error.response?.data?.message || '更新供应商失败');
            Utils.hideLoading(updateBtn);
        });
}

// 确认删除供应商
function confirmDeleteSupplier(supplierId) {
    if (confirm('确定要删除这个供应商吗？如果供应商有关联产品，将无法删除。')) {
        deleteSupplier(supplierId);
    }
}

// 删除供应商
function deleteSupplier(supplierId) {
    SupplierAPI.deleteSupplier(supplierId)
        .then(response => {
            if (response.data.code === 200) {
                Utils.showSuccess('供应商删除成功！');
                loadSuppliers(currentPage);
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('删除供应商失败:', error);
            const message = error.response?.data?.message || '删除供应商失败';
            Utils.showError(message);
        });
}
