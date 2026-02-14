// 产品相关API
const ProductAPI = {
    // 创建产品
    createProduct(data) {
        return axios.post('/api/products', data);
    },
    
    // 获取产品详情
    getProduct(id) {
        return axios.get(`/api/products/${id}`);
    },
    
    // 获取产品列表
    listProducts(limit = 1000, offset = 0) {
        return axios.get('/api/products', { params: { limit, offset } });
    },
    
    // 更新产品
    updateProduct(id, data) {
        return axios.put(`/api/products/${id}`, data);
    },
    
    // 删除产品
    deleteProduct(id) {
        return axios.delete(`/api/products/${id}`);
    },
    
    // 搜索产品
    searchProducts(params) {
        return axios.get('/api/products/search', { params });
    }
};

// 全局变量
let currentPage = 1;
let pageSize = 50;
let totalProducts = 0;
let currentEditingProductId = null;

// 页面加载时加载产品列表（仅在产品页面）
document.addEventListener('DOMContentLoaded', function() {
    // 只在产品页面加载产品列表
    if (document.getElementById('productsTable')) {
        loadProducts();
    }
    
    // 保存产品按钮事件
    document.getElementById('saveProductBtn')?.addEventListener('click', saveProduct);
    
    // 更新产品按钮事件
    document.getElementById('updateProductBtn')?.addEventListener('click', updateProduct);
    
    // 搜索按钮事件
    document.getElementById('searchBtn')?.addEventListener('click', searchProducts);
    
    // 搜索框回车事件
    document.getElementById('searchKeyword')?.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            searchProducts();
        }
    });
    
    // 清空搜索按钮
    document.getElementById('clearSearchBtn')?.addEventListener('click', function() {
        document.getElementById('searchKeyword').value = '';
        document.getElementById('searchBrand').value = '';
        document.getElementById('searchCategory').value = '';
        currentPage = 1;
        loadProducts();
    });
});

// 加载产品列表
function loadProducts(page = 1) {
    currentPage = page;
    const offset = (page - 1) * pageSize;
    
    const tbody = document.getElementById('productsTable');
    tbody.innerHTML = `
        <tr>
            <td colspan="8" class="text-center">
                <div class="spinner-border text-primary" role="status">
                    <span class="visually-hidden">加载中...</span>
                </div>
            </td>
        </tr>
    `;
    
    ProductAPI.listProducts(pageSize, offset)
        .then(response => {
            if (response.data.code === 200) {
                const result = response.data.data;
                const products = result.data || result;
                totalProducts = result.total || products.length;
                
                if (products.length === 0) {
                    tbody.innerHTML = `
                        <tr>
                            <td colspan="8" class="text-center text-muted py-4">
                                <i class="bi bi-inbox" style="font-size: 2rem;"></i>
                                <p class="mt-2">暂无产品数据</p>
                                <button class="btn btn-sm btn-primary" data-bs-toggle="modal" data-bs-target="#addProductModal">
                                    添加第一个产品
                                </button>
                            </td>
                        </tr>
                    `;
                    updatePagination(0);
                    return;
                }
                
                tbody.innerHTML = '';
                products.forEach(product => {
                    const row = document.createElement('tr');
                    row.innerHTML = `
                        <td>${product.id}</td>
                        <td>${product.brand || '-'}</td>
                        <td>${product.name}</td>
                        <td>${product.category_id || '-'}</td>
                        <td class="text-danger fw-bold">${Utils.formatMoney(product.unit_price)}</td>
                        <td>${product.units_in_stock || 0}</td>
                        <td>
                            <button class="btn btn-sm btn-info me-1" onclick="viewProduct(${product.id})" title="查看">
                                <i class="bi bi-eye"></i>
                            </button>
                            <button class="btn btn-sm btn-warning me-1" onclick="editProduct(${product.id})" title="编辑">
                                <i class="bi bi-pencil"></i>
                            </button>
                            <button class="btn btn-sm btn-danger" onclick="confirmDeleteProduct(${product.id})" title="删除">
                                <i class="bi bi-trash"></i>
                            </button>
                        </td>
                    `;
                    tbody.appendChild(row);
                });
                
                // 更新分页信息
                updatePagination(products.length);
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('加载产品列表失败:', error);
            tbody.innerHTML = `
                <tr>
                    <td colspan="8" class="text-center text-danger">
                        加载失败，请刷新页面重试
                    </td>
                </tr>
            `;
        });
}

// 保存产品
function saveProduct() {
    const productData = {
        brand: document.getElementById('productBrand').value,
        name: document.getElementById('productName').value,
        category_id: document.getElementById('productCategory').value,
        bar_code: document.getElementById('productBarCode').value,
        quantity_per_unit: document.getElementById('productUnit').value,
        unit_price: parseFloat(document.getElementById('productPrice').value),
        units_in_stock: parseInt(document.getElementById('productStock').value) || 0,
        units_sell: parseInt(document.getElementById('productSell').value) || 0,
        units_total: parseInt(document.getElementById('productTotal').value) || 0
    };
    
    // 验证必填字段
    if (!productData.name || !productData.unit_price) {
        Utils.showError('请填写产品名称和单价');
        return;
    }
    
    const saveBtn = document.getElementById('saveProductBtn');
    Utils.showLoading(saveBtn);
    
    ProductAPI.createProduct(productData)
        .then(response => {
            if (response.data.code === 201) {
                Utils.showSuccess('产品创建成功！产品ID: ' + response.data.data.id);
                
                // 关闭模态框
                const modal = bootstrap.Modal.getInstance(document.getElementById('addProductModal'));
                modal.hide();
                
                // 清空表单
                document.getElementById('addProductForm').reset();
                
                // 刷新产品列表
                loadProducts();
            } else {
                Utils.showError(response.data.message);
            }
            Utils.hideLoading(saveBtn);
        })
        .catch(error => {
            console.error('创建产品失败:', error);
            Utils.showError('创建产品失败，请先登录');
            Utils.hideLoading(saveBtn);
        });
}

// 查看产品详情
function viewProduct(productId) {
    ProductAPI.getProduct(productId)
        .then(response => {
            if (response.data.code === 200) {
                const product = response.data.data;
                
                // 填充产品详情
                document.getElementById('detailProductId').textContent = product.id;
                document.getElementById('detailProductBrand').textContent = product.brand || '-';
                document.getElementById('detailProductName').textContent = product.name;
                document.getElementById('detailProductCategory').textContent = product.category_id || '-';
                document.getElementById('detailProductBarCode').textContent = product.bar_code || '-';
                document.getElementById('detailProductUnit').textContent = product.quantity_per_unit || '-';
                document.getElementById('detailProductPrice').textContent = Utils.formatMoney(product.unit_price);
                document.getElementById('detailProductStock').textContent = product.units_in_stock || 0;
                document.getElementById('detailProductSell').textContent = product.units_sell || 0;
                document.getElementById('detailProductTotal').textContent = product.units_total || 0;
                
                // 显示模态框
                new bootstrap.Modal(document.getElementById('productDetailModal')).show();
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('获取产品详情失败:', error);
            Utils.showError('获取产品详情失败');
        });
}

// 编辑产品
function editProduct(productId) {
    currentEditingProductId = productId;
    
    // 获取产品详情
    ProductAPI.getProduct(productId)
        .then(response => {
            if (response.data.code === 200) {
                const product = response.data.data;
                
                // 填充编辑表单
                document.getElementById('editProductId').value = product.id;
                document.getElementById('editProductBrand').value = product.brand || '';
                document.getElementById('editProductName').value = product.name || '';
                document.getElementById('editProductCategory').value = product.category_id || '';
                document.getElementById('editProductBarCode').value = product.bar_code || '';
                document.getElementById('editProductUnit').value = product.quantity_per_unit || '';
                document.getElementById('editProductPrice').value = product.unit_price || '';
                document.getElementById('editProductStock').value = product.units_in_stock || 0;
                document.getElementById('editProductSell').value = product.units_sell || 0;
                document.getElementById('editProductTotal').value = product.units_total || 0;
                
                // 显示编辑模态框
                new bootstrap.Modal(document.getElementById('editProductModal')).show();
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('获取产品详情失败:', error);
            Utils.showError('获取产品详情失败');
        });
}

// 更新产品
function updateProduct() {
    if (!currentEditingProductId) {
        Utils.showError('产品ID无效');
        return;
    }
    
    const productData = {
        brand: document.getElementById('editProductBrand').value,
        name: document.getElementById('editProductName').value,
        category_id: document.getElementById('editProductCategory').value || null,
        bar_code: document.getElementById('editProductBarCode').value,
        quantity_per_unit: document.getElementById('editProductUnit').value,
        unit_price: parseFloat(document.getElementById('editProductPrice').value),
        units_in_stock: parseInt(document.getElementById('editProductStock').value) || 0,
        units_sell: parseInt(document.getElementById('editProductSell').value) || 0,
        units_total: parseInt(document.getElementById('editProductTotal').value) || 0
    };
    
    // 验证必填字段
    if (!productData.name || !productData.unit_price) {
        Utils.showError('请填写产品名称和单价');
        return;
    }
    
    const updateBtn = document.getElementById('updateProductBtn');
    Utils.showLoading(updateBtn);
    
    ProductAPI.updateProduct(currentEditingProductId, productData)
        .then(response => {
            if (response.data.code === 200) {
                Utils.showSuccess('产品更新成功！');
                
                // 关闭模态框
                const modal = bootstrap.Modal.getInstance(document.getElementById('editProductModal'));
                modal.hide();
                
                // 刷新产品列表
                loadProducts(currentPage);
                
                currentEditingProductId = null;
            } else {
                Utils.showError(response.data.message);
            }
            Utils.hideLoading(updateBtn);
        })
        .catch(error => {
            console.error('更新产品失败:', error);
            Utils.showError(error.response?.data?.message || '更新产品失败');
            Utils.hideLoading(updateBtn);
        });
}

// 确认删除产品
function confirmDeleteProduct(productId) {
    if (confirm('确定要删除这个产品吗？如果产品已被订单引用，将无法删除。')) {
        deleteProduct(productId);
    }
}

// 删除产品
function deleteProduct(productId) {
    ProductAPI.deleteProduct(productId)
        .then(response => {
            if (response.data.code === 200) {
                Utils.showSuccess('产品删除成功！');
                loadProducts(currentPage);
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('删除产品失败:', error);
            const message = error.response?.data?.message || '删除产品失败';
            Utils.showError(message);
        });
}

// 搜索产品
function searchProducts() {
    const keyword = document.getElementById('searchKeyword')?.value.trim();
    const brand = document.getElementById('searchBrand')?.value.trim();
    const categoryId = document.getElementById('searchCategory')?.value;
    
    const params = {
        limit: pageSize,
        offset: 0
    };
    
    if (keyword) params.keyword = keyword;
    if (brand) params.brand = brand;
    if (categoryId) params.category_id = categoryId;
    
    const tbody = document.getElementById('productsTable');
    tbody.innerHTML = `
        <tr>
            <td colspan="8" class="text-center">
                <div class="spinner-border text-primary" role="status">
                    <span class="visually-hidden">搜索中...</span>
                </div>
            </td>
        </tr>
    `;
    
    ProductAPI.searchProducts(params)
        .then(response => {
            if (response.data.code === 200) {
                const result = response.data.data;
                const products = result.data || result;
                
                if (products.length === 0) {
                    tbody.innerHTML = `
                        <tr>
                            <td colspan="8" class="text-center text-muted py-4">
                                <i class="bi bi-search" style="font-size: 2rem;"></i>
                                <p class="mt-2">未找到匹配的产品</p>
                            </td>
                        </tr>
                    `;
                    return;
                }
                
                tbody.innerHTML = '';
                products.forEach(product => {
                    const row = document.createElement('tr');
                    row.innerHTML = `
                        <td>${product.id}</td>
                        <td>${product.brand || '-'}</td>
                        <td>${product.name}</td>
                        <td>${product.category_id || '-'}</td>
                        <td class="text-danger fw-bold">${Utils.formatMoney(product.unit_price)}</td>
                        <td>${product.units_in_stock || 0}</td>
                        <td>
                            <button class="btn btn-sm btn-info me-1" onclick="viewProduct(${product.id})" title="查看">
                                <i class="bi bi-eye"></i>
                            </button>
                            <button class="btn btn-sm btn-warning me-1" onclick="editProduct(${product.id})" title="编辑">
                                <i class="bi bi-pencil"></i>
                            </button>
                            <button class="btn btn-sm btn-danger" onclick="confirmDeleteProduct(${product.id})" title="删除">
                                <i class="bi bi-trash"></i>
                            </button>
                        </td>
                    `;
                    tbody.appendChild(row);
                });
                
                // 显示搜索结果数量
                if (result.total !== undefined) {
                    Utils.showSuccess(`找到 ${result.total} 个匹配的产品`);
                }
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('搜索产品失败:', error);
            tbody.innerHTML = `
                <tr>
                    <td colspan="8" class="text-center text-danger">
                        搜索失败，请重试
                    </td>
                </tr>
            `;
        });
}

// 更新分页信息
function updatePagination(itemCount) {
    const totalPages = Math.ceil(totalProducts / pageSize);
    
    // 更新分页信息文本
    const paginationInfo = document.getElementById('paginationInfo');
    if (paginationInfo) {
        const start = (currentPage - 1) * pageSize + 1;
        const end = Math.min(start + itemCount - 1, totalProducts);
        paginationInfo.textContent = `显示 ${start}-${end} 条，共 ${totalProducts} 条`;
    }
    
    // 更新分页按钮
    const paginationContainer = document.getElementById('paginationContainer');
    if (paginationContainer) {
        let paginationHTML = '<nav><ul class="pagination justify-content-center mb-0">';
        
        // 上一页按钮
        paginationHTML += `
            <li class="page-item ${currentPage === 1 ? 'disabled' : ''}">
                <a class="page-link" href="#" onclick="loadProducts(${currentPage - 1}); return false;">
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
                    <a class="page-link" href="#" onclick="loadProducts(1); return false;">1</a>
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
                    <a class="page-link" href="#" onclick="loadProducts(${i}); return false;">${i}</a>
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
                    <a class="page-link" href="#" onclick="loadProducts(${totalPages}); return false;">${totalPages}</a>
                </li>
            `;
        }
        
        // 下一页按钮
        paginationHTML += `
            <li class="page-item ${currentPage === totalPages || totalPages === 0 ? 'disabled' : ''}">
                <a class="page-link" href="#" onclick="loadProducts(${currentPage + 1}); return false;">
                    下一页 <i class="bi bi-chevron-right"></i>
                </a>
            </li>
        `;
        
        paginationHTML += '</ul></nav>';
        paginationContainer.innerHTML = paginationHTML;
    }
    
    // 兼容旧的分页按钮（如果存在）
    const prevBtn = document.getElementById('prevPageBtn');
    const nextBtn = document.getElementById('nextPageBtn');
    
    if (prevBtn) {
        prevBtn.disabled = currentPage === 1;
        prevBtn.onclick = () => loadProducts(currentPage - 1);
    }
    
    if (nextBtn) {
        nextBtn.disabled = currentPage === totalPages || totalPages === 0;
        nextBtn.onclick = () => loadProducts(currentPage + 1);
    }
}
