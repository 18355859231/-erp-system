// 订单相关API
const OrderAPI = {
    // 创建订单
    createOrder(data) {
        return axios.post('/api/orders', data);
    },
    
    // 获取订单详情
    getOrder(id) {
        return axios.get(`/api/orders/${id}`);
    },
    
    // 获取订单列表
    listOrders(limit = 50, offset = 0) {
        return axios.get('/api/orders', { params: { limit, offset } });
    },
    
    // 更新订单
    updateOrder(id, data) {
        return axios.put(`/api/orders/${id}`, data);
    },
    
    // 取消订单
    cancelOrder(id) {
        return axios.delete(`/api/orders/${id}`);
    },
    
    // 搜索订单
    searchOrders(params) {
        return axios.get('/api/orders/search', { params });
    }
};

// 订单商品列表
let orderItems = [];
let currentPage = 1;
let pageSize = 50;
let totalOrders = 0;
let currentEditingOrderId = null;

// 页面加载
document.addEventListener('DOMContentLoaded', function() {
    // 加载订单列表
    if (document.getElementById('ordersTable')) {
        loadOrders();
    }
    
    // 提交订单按钮事件
    document.getElementById('submitOrderBtn')?.addEventListener('click', submitOrder);
    
    // 更新订单按钮事件
    document.getElementById('updateOrderBtn')?.addEventListener('click', updateOrder);
    
    // 搜索按钮事件
    document.getElementById('searchOrderBtn')?.addEventListener('click', searchOrders);
    
    // 清空搜索按钮
    document.getElementById('clearOrderSearchBtn')?.addEventListener('click', function() {
        document.getElementById('searchOrderId').value = '';
        document.getElementById('searchCustomerId').value = '';
        document.getElementById('searchEmployeeId').value = '';
        document.getElementById('searchStartDate').value = '';
        document.getElementById('searchEndDate').value = '';
        currentPage = 1;
        loadOrders();
    });
});

// 添加商品到订单
function addProductToOrder() {
    const productId = document.getElementById('orderProductId').value;
    const quantity = parseInt(document.getElementById('orderQuantity').value);
    const unitPrice = parseFloat(document.getElementById('orderUnitPrice').value);
    const discount = parseFloat(document.getElementById('orderDiscount').value) || 0;
    
    if (!productId || !quantity || !unitPrice) {
        Utils.showError('请填写完整的商品信息');
        return;
    }
    
    // 验证商品是否存在并获取商品信息
    ProductAPI.getProduct(productId)
        .then(response => {
            if (response.data.code === 200) {
                const product = response.data.data;
                const actualUnitPrice = unitPrice * (1 - discount);
                
                orderItems.push({
                    product_id: parseInt(productId),
                    product_name: product.name,  // 添加商品名称
                    product_brand: product.brand || '',  // 添加品牌
                    quantity: quantity,
                    unit_price: unitPrice,
                    actual_unit_price: actualUnitPrice,
                    discount: discount
                });
                
                // 更新订单商品列表显示
                updateOrderItemsDisplay();
                
                // 清空输入框
                document.getElementById('orderProductId').value = '';
                document.getElementById('orderQuantity').value = '';
                document.getElementById('orderUnitPrice').value = '';
                document.getElementById('orderDiscount').value = '0';
                
                Utils.showSuccess(`已添加商品：${product.name}`);
            } else {
                Utils.showError('商品不存在，请检查商品ID');
            }
        })
        .catch(error => {
            console.error('查询商品失败:', error);
            Utils.showError('商品ID不存在或查询失败');
        });
}

// 更新订单商品列表显示
function updateOrderItemsDisplay() {
    const tbody = document.getElementById('orderItemsTableBody');
    tbody.innerHTML = '';
    
    if (orderItems.length === 0) {
        tbody.innerHTML = '<tr><td colspan="8" class="text-center text-muted">暂无商品</td></tr>';
        document.getElementById('orderTotalAmount').textContent = '¥0.00';
        return;
    }
    
    let totalAmount = 0;
    orderItems.forEach((item, index) => {
        const subtotal = item.actual_unit_price * item.quantity;
        totalAmount += subtotal;
        
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${item.product_id}</td>
            <td>${item.product_name || '-'}<br><small class="text-muted">${item.product_brand || ''}</small></td>
            <td>${item.quantity}</td>
            <td>${Utils.formatMoney(item.unit_price)}</td>
            <td>${(item.discount * 100).toFixed(0)}%</td>
            <td>${Utils.formatMoney(item.actual_unit_price)}</td>
            <td>${Utils.formatMoney(subtotal)}</td>
            <td>
                <button class="btn btn-sm btn-danger" onclick="removeOrderItem(${index})">
                    <i class="bi bi-trash"></i>
                </button>
            </td>
        `;
        tbody.appendChild(row);
    });
    
    document.getElementById('orderTotalAmount').textContent = Utils.formatMoney(totalAmount);
}

// 删除订单商品
function removeOrderItem(index) {
    orderItems.splice(index, 1);
    updateOrderItemsDisplay();
}

// 提交订单
function submitOrder() {
    if (orderItems.length === 0) {
        Utils.showError('请至少添加一个商品');
        return;
    }
    
    const orderData = {
        customer_id: parseInt(document.getElementById('orderCustomerId').value),
        employee_id: document.getElementById('orderEmployeeId').value,
        order_date: new Date().toISOString(),
        arrival_date: document.getElementById('orderArrivalDate').value || null,
        shipper_id: parseInt(document.getElementById('orderShipperId').value) || null,
        freight: parseFloat(document.getElementById('orderFreight').value) || 0,
        contact: document.getElementById('orderContact').value,
        phone: document.getElementById('orderPhone').value,
        ship_address: document.getElementById('orderAddress').value,
        tracking_number: document.getElementById('orderTrackingNumber').value,
        items: orderItems
    };
    
    // 验证必填字段
    if (!orderData.customer_id || !orderData.employee_id || !orderData.contact || 
        !orderData.phone || !orderData.ship_address) {
        Utils.showError('请填写所有必填字段');
        return;
    }
    
    const submitBtn = document.getElementById('submitOrderBtn');
    Utils.showLoading(submitBtn);
    
    OrderAPI.createOrder(orderData)
        .then(response => {
            if (response.data.code === 201) {
                Utils.showSuccess('订单创建成功！订单ID: ' + response.data.data.id);
                
                // 关闭模态框
                const modal = bootstrap.Modal.getInstance(document.getElementById('createOrderModal'));
                modal.hide();
                
                // 清空表单和商品列表
                document.getElementById('createOrderForm').reset();
                orderItems = [];
                updateOrderItemsDisplay();
                
                // 刷新订单列表（如果有的话）
                // loadOrders();
            } else {
                Utils.showError(response.data.message);
            }
            Utils.hideLoading(submitBtn);
        })
        .catch(error => {
            console.error('创建订单失败:', error);
            Utils.showError('创建订单失败，请检查输入信息');
            Utils.hideLoading(submitBtn);
        });
}

// 搜索订单
function searchOrder() {
    const orderId = document.getElementById('searchInput').value.trim();
    if (!orderId) {
        Utils.showError('请输入订单ID');
        return;
    }
    
    viewOrder(orderId);
}

// 查看订单详情
function viewOrder(orderId) {
    OrderAPI.getOrder(orderId)
        .then(response => {
            if (response.data.code === 200) {
                const order = response.data.data;
                
                // 填充订单基本信息
                document.getElementById('detailOrderId').textContent = order.id;
                document.getElementById('detailCustomerId').textContent = order.customer_id;
                document.getElementById('detailEmployeeId').textContent = order.employee_id;
                document.getElementById('detailOrderDate').textContent = Utils.formatDate(order.order_date);
                document.getElementById('detailArrivalDate').textContent = Utils.formatDate(order.arrival_date);
                document.getElementById('detailShipDate').textContent = Utils.formatDate(order.ship_date) || '未发货';
                
                // 填充收货信息
                document.getElementById('detailContact').textContent = order.contact;
                document.getElementById('detailPhone').textContent = order.phone;
                document.getElementById('detailAddress').textContent = order.ship_address || '-';
                document.getElementById('detailShipperId').textContent = order.shipper_id || '-';
                document.getElementById('detailTrackingNumber').textContent = order.tracking_number || '-';
                document.getElementById('detailFreight').textContent = Utils.formatMoney(order.freight);
                
                // 填充订单明细
                const tbody = document.getElementById('detailOrderItemsBody');
                tbody.innerHTML = '';
                let totalAmount = 0;
                
                if (order.items && order.items.length > 0) {
                    order.items.forEach(item => {
                        const subtotal = item.actual_unit_price * item.quantity;
                        totalAmount += subtotal;
                        
                        const row = document.createElement('tr');
                        row.innerHTML = `
                            <td>${item.product_id}</td>
                            <td>${item.quantity}</td>
                            <td>${Utils.formatMoney(item.unit_price)}</td>
                            <td>${(item.discount * 100).toFixed(0)}%</td>
                            <td>${Utils.formatMoney(item.actual_unit_price)}</td>
                            <td>${Utils.formatMoney(subtotal)}</td>
                        `;
                        tbody.appendChild(row);
                    });
                }
                
                // 显示订单总金额
                document.getElementById('detailTotalAmount').textContent = Utils.formatMoney(totalAmount);
                
                // 显示模态框
                new bootstrap.Modal(document.getElementById('orderDetailModal')).show();
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('获取订单详情失败:', error);
            Utils.showError('获取订单详情失败，请检查订单ID是否正确');
        });
}

// 加载订单列表
function loadOrders(page = 1) {
    currentPage = page;
    const offset = (page - 1) * pageSize;
    
    const tbody = document.getElementById('ordersTable');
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
    
    OrderAPI.listOrders(pageSize, offset)
        .then(response => {
            if (response.data.code === 200) {
                const result = response.data.data;
                const orders = result.data || [];
                totalOrders = result.total || orders.length;
                
                if (orders.length === 0) {
                    tbody.innerHTML = `
                        <tr>
                            <td colspan="7" class="text-center text-muted py-4">
                                <i class="bi bi-inbox" style="font-size: 2rem;"></i>
                                <p class="mt-2">暂无订单数据</p>
                            </td>
                        </tr>
                    `;
                    updateOrderPagination(0);
                    return;
                }
                
                tbody.innerHTML = '';
                orders.forEach(order => {
                    const row = document.createElement('tr');
                    row.innerHTML = `
                        <td>${order.id}</td>
                        <td>${order.customer_id}</td>
                        <td>${order.employee_id}</td>
                        <td>${Utils.formatDate(order.order_date)}</td>
                        <td>${order.contact}</td>
                        <td>${Utils.formatMoney(order.freight)}</td>
                        <td>
                            <button class="btn btn-sm btn-info me-1" onclick="viewOrder('${order.id}')" title="查看">
                                <i class="bi bi-eye"></i>
                            </button>
                            <button class="btn btn-sm btn-warning me-1" onclick="editOrder('${order.id}')" title="编辑">
                                <i class="bi bi-pencil"></i>
                            </button>
                            <button class="btn btn-sm btn-danger" onclick="confirmCancelOrder('${order.id}')" title="取消">
                                <i class="bi bi-x-circle"></i>
                            </button>
                        </td>
                    `;
                    tbody.appendChild(row);
                });
                
                // 更新分页信息
                updateOrderPagination(orders.length);
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('加载订单列表失败:', error);
            tbody.innerHTML = `
                <tr>
                    <td colspan="7" class="text-center text-danger">
                        加载失败，请刷新页面重试
                    </td>
                </tr>
            `;
        });
}

// 编辑订单
function editOrder(orderId) {
    currentEditingOrderId = orderId;
    
    OrderAPI.getOrder(orderId)
        .then(response => {
            if (response.data.code === 200) {
                const order = response.data.data;
                
                // 填充编辑表单
                document.getElementById('editOrderId').value = order.id;
                document.getElementById('editShipDate').value = order.ship_date ? order.ship_date.split('T')[0] : '';
                document.getElementById('editArrivalDate').value = order.arrival_date ? order.arrival_date.split('T')[0] : '';
                document.getElementById('editFreight').value = order.freight || 0;
                document.getElementById('editContact').value = order.contact || '';
                document.getElementById('editPhone').value = order.phone || '';
                document.getElementById('editShipAddress').value = order.ship_address || '';
                document.getElementById('editTrackingNumber').value = order.tracking_number || '';
                document.getElementById('editShipperId').value = order.shipper_id || '';
                
                // 显示编辑模态框
                new bootstrap.Modal(document.getElementById('editOrderModal')).show();
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('获取订单详情失败:', error);
            Utils.showError('获取订单详情失败');
        });
}

// 更新订单
function updateOrder() {
    if (!currentEditingOrderId) {
        Utils.showError('订单ID无效');
        return;
    }
    
    const orderData = {
        ship_date: document.getElementById('editShipDate').value || null,
        arrival_date: document.getElementById('editArrivalDate').value || null,
        freight: parseFloat(document.getElementById('editFreight').value) || 0,
        contact: document.getElementById('editContact').value,
        phone: document.getElementById('editPhone').value,
        ship_address: document.getElementById('editShipAddress').value,
        tracking_number: document.getElementById('editTrackingNumber').value,
        shipper_id: parseInt(document.getElementById('editShipperId').value) || null
    };
    
    const updateBtn = document.getElementById('updateOrderBtn');
    Utils.showLoading(updateBtn);
    
    OrderAPI.updateOrder(currentEditingOrderId, orderData)
        .then(response => {
            if (response.data.code === 200) {
                Utils.showSuccess('订单更新成功！');
                
                // 关闭模态框
                const modal = bootstrap.Modal.getInstance(document.getElementById('editOrderModal'));
                modal.hide();
                
                // 刷新订单列表
                loadOrders(currentPage);
                
                currentEditingOrderId = null;
            } else {
                Utils.showError(response.data.message);
            }
            Utils.hideLoading(updateBtn);
        })
        .catch(error => {
            console.error('更新订单失败:', error);
            Utils.showError(error.response?.data?.message || '更新订单失败');
            Utils.hideLoading(updateBtn);
        });
}

// 确认取消订单
function confirmCancelOrder(orderId) {
    if (confirm('确定要取消这个订单吗？已发货的订单无法取消。')) {
        cancelOrder(orderId);
    }
}

// 取消订单
function cancelOrder(orderId) {
    OrderAPI.cancelOrder(orderId)
        .then(response => {
            if (response.data.code === 200) {
                Utils.showSuccess('订单取消成功！');
                loadOrders(currentPage);
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('取消订单失败:', error);
            const message = error.response?.data?.message || '取消订单失败';
            Utils.showError(message);
        });
}

// 搜索订单
function searchOrders() {
    const orderId = document.getElementById('searchOrderId')?.value.trim();
    const customerId = document.getElementById('searchCustomerId')?.value;
    const employeeId = document.getElementById('searchEmployeeId')?.value.trim();
    const startDate = document.getElementById('searchStartDate')?.value;
    const endDate = document.getElementById('searchEndDate')?.value;
    
    const params = {
        limit: pageSize,
        offset: 0
    };
    
    if (orderId) params.order_id = orderId;
    if (customerId) params.customer_id = customerId;
    if (employeeId) params.employee_id = employeeId;
    if (startDate) params.start_date = startDate;
    if (endDate) params.end_date = endDate;
    
    const tbody = document.getElementById('ordersTable');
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
    
    OrderAPI.searchOrders(params)
        .then(response => {
            if (response.data.code === 200) {
                const result = response.data.data;
                const orders = result.data || result;
                
                if (orders.length === 0) {
                    tbody.innerHTML = `
                        <tr>
                            <td colspan="7" class="text-center text-muted py-4">
                                <i class="bi bi-search" style="font-size: 2rem;"></i>
                                <p class="mt-2">未找到匹配的订单</p>
                            </td>
                        </tr>
                    `;
                    return;
                }
                
                tbody.innerHTML = '';
                orders.forEach(order => {
                    const row = document.createElement('tr');
                    row.innerHTML = `
                        <td>${order.id}</td>
                        <td>${order.customer_id}</td>
                        <td>${order.employee_id}</td>
                        <td>${Utils.formatDate(order.order_date)}</td>
                        <td>${order.contact}</td>
                        <td>${Utils.formatMoney(order.freight)}</td>
                        <td>
                            <button class="btn btn-sm btn-info me-1" onclick="viewOrder('${order.id}')" title="查看">
                                <i class="bi bi-eye"></i>
                            </button>
                            <button class="btn btn-sm btn-warning me-1" onclick="editOrder('${order.id}')" title="编辑">
                                <i class="bi bi-pencil"></i>
                            </button>
                            <button class="btn btn-sm btn-danger" onclick="confirmCancelOrder('${order.id}')" title="取消">
                                <i class="bi bi-x-circle"></i>
                            </button>
                        </td>
                    `;
                    tbody.appendChild(row);
                });
                
                // 显示搜索结果数量
                if (result.total !== undefined) {
                    Utils.showSuccess(`找到 ${result.total} 个匹配的订单`);
                }
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('搜索订单失败:', error);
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
function updateOrderPagination(itemCount) {
    const totalPages = Math.ceil(totalOrders / pageSize);
    
    // 更新分页信息文本
    const paginationInfo = document.getElementById('orderPaginationInfo');
    if (paginationInfo) {
        const start = (currentPage - 1) * pageSize + 1;
        const end = Math.min(start + itemCount - 1, totalOrders);
        paginationInfo.textContent = `显示 ${start}-${end} 条，共 ${totalOrders} 条`;
    }
    
    // 更新分页按钮
    const paginationContainer = document.getElementById('orderPaginationContainer');
    if (paginationContainer) {
        let paginationHTML = '<nav><ul class="pagination justify-content-center mb-0">';
        
        // 上一页按钮
        paginationHTML += `
            <li class="page-item ${currentPage === 1 ? 'disabled' : ''}">
                <a class="page-link" href="#" onclick="loadOrders(${currentPage - 1}); return false;">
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
                    <a class="page-link" href="#" onclick="loadOrders(1); return false;">1</a>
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
                    <a class="page-link" href="#" onclick="loadOrders(${i}); return false;">${i}</a>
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
                    <a class="page-link" href="#" onclick="loadOrders(${totalPages}); return false;">${totalPages}</a>
                </li>
            `;
        }
        
        // 下一页按钮
        paginationHTML += `
            <li class="page-item ${currentPage === totalPages || totalPages === 0 ? 'disabled' : ''}">
                <a class="page-link" href="#" onclick="loadOrders(${currentPage + 1}); return false;">
                    下一页 <i class="bi bi-chevron-right"></i>
                </a>
            </li>
        `;
        
        paginationHTML += '</ul></nav>';
        paginationContainer.innerHTML = paginationHTML;
    }
}
