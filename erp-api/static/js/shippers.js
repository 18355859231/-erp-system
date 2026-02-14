// 运输商相关API
const ShipperAPI = {
    // 创建运输商
    createShipper(data) {
        return axios.post('/api/shippers', data);
    },
    
    // 获取运输商列表
    listShippers(limit = 1000, offset = 0) {
        return axios.get('/api/shippers', { params: { limit, offset } });
    },
    
    // 获取运输商详情
    getShipper(id) {
        return axios.get(`/api/shippers/${id}`);
    },
    
    // 更新运输商
    updateShipper(id, data) {
        return axios.put(`/api/shippers/${id}`, data);
    },
    
    // 删除运输商
    deleteShipper(id) {
        return axios.delete(`/api/shippers/${id}`);
    }
};

// 全局变量
let currentPage = 1;
let pageSize = 50;
let totalShippers = 0;
let currentEditingShipperId = null;

// 页面加载时加载运输商列表
document.addEventListener('DOMContentLoaded', function() {
    loadShippers();
    
    // 保存运输商按钮
    document.getElementById('saveShipperBtn')?.addEventListener('click', saveShipper);
    
    // 更新运输商按钮
    document.getElementById('updateShipperBtn')?.addEventListener('click', updateShipper);
});

// 加载运输商列表
function loadShippers(page = 1) {
    currentPage = page;
    const offset = (page - 1) * pageSize;
    
    const tbody = document.getElementById('shippersTable');
    tbody.innerHTML = `
        <tr>
            <td colspan="4" class="text-center">
                <div class="spinner-border text-primary" role="status">
                    <span class="visually-hidden">加载中...</span>
                </div>
            </td>
        </tr>
    `;
    
    ShipperAPI.listShippers(pageSize, offset)
        .then(response => {
            if (response.data.code === 200) {
                const result = response.data.data;
                const shippers = result.data || result;
                totalShippers = result.total || shippers.length;
                
                if (shippers.length === 0) {
                    tbody.innerHTML = `
                        <tr>
                            <td colspan="4" class="text-center text-muted py-4">
                                <i class="bi bi-inbox" style="font-size: 2rem;"></i>
                                <p class="mt-2">暂无运输商数据</p>
                            </td>
                        </tr>
                    `;
                    updateShipperPagination(0);
                    return;
                }
                
                tbody.innerHTML = '';
                shippers.forEach(shipper => {
                    const row = document.createElement('tr');
                    row.innerHTML = `
                        <td>${shipper.id}</td>
                        <td>${shipper.name || '-'}</td>
                        <td>${shipper.phone || '-'}</td>
                        <td>
                            <button class="btn btn-sm btn-info me-1" onclick="viewShipper(${shipper.id})" title="查看">
                                <i class="bi bi-eye"></i>
                            </button>
                            <button class="btn btn-sm btn-warning me-1" onclick="editShipper(${shipper.id})" title="编辑">
                                <i class="bi bi-pencil"></i>
                            </button>
                            <button class="btn btn-sm btn-danger" onclick="confirmDeleteShipper(${shipper.id})" title="删除">
                                <i class="bi bi-trash"></i>
                            </button>
                        </td>
                    `;
                    tbody.appendChild(row);
                });
                
                updateShipperPagination(shippers.length);
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('加载运输商列表失败:', error);
            tbody.innerHTML = `
                <tr>
                    <td colspan="4" class="text-center text-danger">
                        加载失败，请刷新页面重试
                    </td>
                </tr>
            `;
        });
}

// 更新分页信息
function updateShipperPagination(itemCount) {
    const totalPages = Math.ceil(totalShippers / pageSize);
    
    const paginationInfo = document.getElementById('shipperPaginationInfo');
    if (paginationInfo) {
        const start = (currentPage - 1) * pageSize + 1;
        const end = Math.min(start + itemCount - 1, totalShippers);
        paginationInfo.textContent = `显示 ${start}-${end} 条，共 ${totalShippers} 条`;
    }
    
    const paginationContainer = document.getElementById('shipperPaginationContainer');
    if (paginationContainer) {
        let paginationHTML = '<nav><ul class="pagination justify-content-center mb-0">';
        
        paginationHTML += `
            <li class="page-item ${currentPage === 1 ? 'disabled' : ''}">
                <a class="page-link" href="#" onclick="loadShippers(${currentPage - 1}); return false;">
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
                    <a class="page-link" href="#" onclick="loadShippers(1); return false;">1</a>
                </li>
            `;
            if (startPage > 2) {
                paginationHTML += '<li class="page-item disabled"><span class="page-link">...</span></li>';
            }
        }
        
        for (let i = startPage; i <= endPage; i++) {
            paginationHTML += `
                <li class="page-item ${i === currentPage ? 'active' : ''}">
                    <a class="page-link" href="#" onclick="loadShippers(${i}); return false;">${i}</a>
                </li>
            `;
        }
        
        if (endPage < totalPages) {
            if (endPage < totalPages - 1) {
                paginationHTML += '<li class="page-item disabled"><span class="page-link">...</span></li>';
            }
            paginationHTML += `
                <li class="page-item">
                    <a class="page-link" href="#" onclick="loadShippers(${totalPages}); return false;">${totalPages}</a>
                </li>
            `;
        }
        
        paginationHTML += `
            <li class="page-item ${currentPage === totalPages || totalPages === 0 ? 'disabled' : ''}">
                <a class="page-link" href="#" onclick="loadShippers(${currentPage + 1}); return false;">
                    下一页 <i class="bi bi-chevron-right"></i>
                </a>
            </li>
        `;
        
        paginationHTML += '</ul></nav>';
        paginationContainer.innerHTML = paginationHTML;
    }
}

// 保存运输商
function saveShipper() {
    const shipperData = {
        name: document.getElementById('shipperName').value,
        phone: document.getElementById('shipperPhone').value
    };
    
    // 验证必填字段
    if (!shipperData.name || !shipperData.phone) {
        Utils.showError('请填写运输商名称和联系电话');
        return;
    }
    
    const saveBtn = document.getElementById('saveShipperBtn');
    Utils.showLoading(saveBtn);
    
    ShipperAPI.createShipper(shipperData)
        .then(response => {
            if (response.data.code === 201) {
                Utils.showSuccess('运输商创建成功！运输商ID: ' + response.data.data.id);
                
                const modal = bootstrap.Modal.getInstance(document.getElementById('addShipperModal'));
                modal.hide();
                
                document.getElementById('addShipperForm').reset();
                loadShippers(currentPage);
            } else {
                Utils.showError(response.data.message);
            }
            Utils.hideLoading(saveBtn);
        })
        .catch(error => {
            console.error('创建运输商失败:', error);
            Utils.showError('创建运输商失败，请先登录');
            Utils.hideLoading(saveBtn);
        });
}

// 查看运输商详情
function viewShipper(shipperId) {
    ShipperAPI.getShipper(shipperId)
        .then(response => {
            if (response.data.code === 200) {
                const shipper = response.data.data;
                
                // 填充运输商信息
                document.getElementById('detailShipperId').textContent = shipper.id;
                document.getElementById('detailShipperName').textContent = shipper.name || '-';
                document.getElementById('detailPhone').textContent = shipper.phone || '-';
                
                // 显示模态框
                new bootstrap.Modal(document.getElementById('shipperDetailModal')).show();
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('获取运输商详情失败:', error);
            Utils.showError('获取运输商详情失败');
        });
}

// 编辑运输商
function editShipper(shipperId) {
    currentEditingShipperId = shipperId;
    
    ShipperAPI.getShipper(shipperId)
        .then(response => {
            if (response.data.code === 200) {
                const shipper = response.data.data;
                
                document.getElementById('editShipperId').value = shipper.id;
                document.getElementById('editShipperName').value = shipper.name || '';
                document.getElementById('editShipperPhone').value = shipper.phone || '';
                
                new bootstrap.Modal(document.getElementById('editShipperModal')).show();
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('获取运输商详情失败:', error);
            Utils.showError('获取运输商详情失败');
        });
}

// 更新运输商
function updateShipper() {
    if (!currentEditingShipperId) {
        Utils.showError('运输商ID无效');
        return;
    }
    
    const shipperData = {
        name: document.getElementById('editShipperName').value,
        phone: document.getElementById('editShipperPhone').value
    };
    
    if (!shipperData.name) {
        Utils.showError('请填写运输商名称');
        return;
    }
    
    const updateBtn = document.getElementById('updateShipperBtn');
    Utils.showLoading(updateBtn);
    
    ShipperAPI.updateShipper(currentEditingShipperId, shipperData)
        .then(response => {
            if (response.data.code === 200) {
                Utils.showSuccess('运输商更新成功！');
                
                const modal = bootstrap.Modal.getInstance(document.getElementById('editShipperModal'));
                modal.hide();
                
                loadShippers(currentPage);
                currentEditingShipperId = null;
            } else {
                Utils.showError(response.data.message);
            }
            Utils.hideLoading(updateBtn);
        })
        .catch(error => {
            console.error('更新运输商失败:', error);
            Utils.showError(error.response?.data?.message || '更新运输商失败');
            Utils.hideLoading(updateBtn);
        });
}

// 确认删除运输商
function confirmDeleteShipper(shipperId) {
    if (confirm('确定要删除这个运输商吗？如果运输商有关联订单，将无法删除。')) {
        deleteShipper(shipperId);
    }
}

// 删除运输商
function deleteShipper(shipperId) {
    ShipperAPI.deleteShipper(shipperId)
        .then(response => {
            if (response.data.code === 200) {
                Utils.showSuccess('运输商删除成功！');
                loadShippers(currentPage);
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('删除运输商失败:', error);
            const message = error.response?.data?.message || '删除运输商失败';
            Utils.showError(message);
        });
}
