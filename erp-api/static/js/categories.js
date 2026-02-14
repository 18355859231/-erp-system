// 分类相关API
const CategoryAPI = {
    // 根据层级查询分类
    getCategoriesByLevel(level) {
        return axios.get(`/api/categories/level/${level}`);
    },
    
    // 根据ID查询分类
    getCategoryById(id) {
        return axios.get(`/api/categories/${id}`);
    },
    
    // 创建分类
    createCategory(data) {
        return axios.post('/api/categories', data);
    },
    
    // 更新分类
    updateCategory(id, data) {
        return axios.put(`/api/categories/${id}`, data);
    },
    
    // 删除分类
    deleteCategory(id) {
        return axios.delete(`/api/categories/${id}`);
    }
};

// 当前选中的分类
let selectedLevel1 = null;
let selectedLevel2 = null;
let currentEditingCategoryId = null;

// 页面加载
document.addEventListener('DOMContentLoaded', function() {
    loadLevel1Categories();
    
    // 保存分类按钮
    document.getElementById('saveCategoryBtn')?.addEventListener('click', saveCategory);
    
    // 更新分类按钮
    document.getElementById('updateCategoryBtn')?.addEventListener('click', updateCategory);
});

// 加载一级分类
function loadLevel1Categories() {
    const container = document.getElementById('level1Categories');
    container.innerHTML = `
        <div class="text-center py-4">
            <div class="spinner-border text-primary" role="status">
                <span class="visually-hidden">加载中...</span>
            </div>
        </div>
    `;
    
    CategoryAPI.getCategoriesByLevel(1)
        .then(response => {
            if (response.data.code === 200) {
                const categories = response.data.data;
                
                if (categories.length === 0) {
                    container.innerHTML = `
                        <div class="empty-state">
                            <i class="bi bi-inbox"></i>
                            <p>暂无分类数据</p>
                        </div>
                    `;
                    return;
                }
                
                container.innerHTML = '';
                categories.forEach(category => {
                    const categoryItem = document.createElement('div');
                    categoryItem.className = 'category-item';
                    categoryItem.innerHTML = `
                        <div class="category-name" onclick="selectLevel1Category('${category.id}', '${category.name}')">
                            <i class="bi bi-folder"></i>
                            ${category.name}
                            <i class="bi bi-chevron-right float-end"></i>
                        </div>
                        <div class="category-actions">
                            <button class="btn btn-sm btn-warning me-1" onclick="event.stopPropagation(); editCategory('${category.id}')" title="编辑">
                                <i class="bi bi-pencil"></i>
                            </button>
                            <button class="btn btn-sm btn-danger" onclick="event.stopPropagation(); confirmDeleteCategory('${category.id}')" title="删除">
                                <i class="bi bi-trash"></i>
                            </button>
                        </div>
                    `;
                    container.appendChild(categoryItem);
                });
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('加载一级分类失败:', error);
            container.innerHTML = `
                <div class="text-center text-danger">
                    加载失败，请刷新页面重试
                </div>
            `;
        });
}

// 选择一级分类
function selectLevel1Category(id, name) {
    selectedLevel1 = id;
    selectedLevel2 = null;
    
    // 显示分类详情
    showCategoryDetail(id, name, 1);
    
    // 加载二级分类
    loadLevel2Categories(id);
    
    // 清空三级分类
    document.getElementById('level3Categories').innerHTML = `
        <div class="empty-state">
            <i class="bi bi-arrow-left"></i>
            <p>请选择二级分类</p>
        </div>
    `;
}

// 加载二级分类
function loadLevel2Categories(parentId) {
    const container = document.getElementById('level2Categories');
    container.innerHTML = `
        <div class="text-center py-4">
            <div class="spinner-border text-primary" role="status">
                <span class="visually-hidden">加载中...</span>
            </div>
        </div>
    `;
    
    CategoryAPI.getCategoriesByLevel(2)
        .then(response => {
            if (response.data.code === 200) {
                const categories = response.data.data.filter(c => c.parent_id === parentId);
                
                if (categories.length === 0) {
                    container.innerHTML = `
                        <div class="empty-state">
                            <i class="bi bi-inbox"></i>
                            <p>该分类下暂无子分类</p>
                        </div>
                    `;
                    return;
                }
                
                container.innerHTML = '';
                categories.forEach(category => {
                    const categoryItem = document.createElement('div');
                    categoryItem.className = 'category-item';
                    categoryItem.innerHTML = `
                        <div class="category-name" onclick="selectLevel2Category('${category.id}', '${category.name}')">
                            <i class="bi bi-folder-fill"></i>
                            ${category.name}
                            <i class="bi bi-chevron-right float-end"></i>
                        </div>
                        <div class="category-actions">
                            <button class="btn btn-sm btn-warning me-1" onclick="event.stopPropagation(); editCategory('${category.id}')" title="编辑">
                                <i class="bi bi-pencil"></i>
                            </button>
                            <button class="btn btn-sm btn-danger" onclick="event.stopPropagation(); confirmDeleteCategory('${category.id}')" title="删除">
                                <i class="bi bi-trash"></i>
                            </button>
                        </div>
                    `;
                    container.appendChild(categoryItem);
                });
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('加载二级分类失败:', error);
            container.innerHTML = `
                <div class="text-center text-danger">
                    加载失败
                </div>
            `;
        });
}

// 选择二级分类
function selectLevel2Category(id, name) {
    selectedLevel2 = id;
    
    // 显示分类详情
    showCategoryDetail(id, name, 2);
    
    // 加载三级分类
    loadLevel3Categories(id);
}

// 加载三级分类
function loadLevel3Categories(parentId) {
    const container = document.getElementById('level3Categories');
    container.innerHTML = `
        <div class="text-center py-4">
            <div class="spinner-border text-primary" role="status">
                <span class="visually-hidden">加载中...</span>
            </div>
        </div>
    `;
    
    CategoryAPI.getCategoriesByLevel(3)
        .then(response => {
            if (response.data.code === 200) {
                const categories = response.data.data.filter(c => c.parent_id === parentId);
                
                if (categories.length === 0) {
                    container.innerHTML = `
                        <div class="empty-state">
                            <i class="bi bi-inbox"></i>
                            <p>该分类下暂无子分类</p>
                        </div>
                    `;
                    return;
                }
                
                container.innerHTML = '';
                categories.forEach(category => {
                    const categoryItem = document.createElement('div');
                    categoryItem.className = 'category-item';
                    categoryItem.innerHTML = `
                        <div class="category-name" onclick="showCategoryDetail('${category.id}', '${category.name}', 3)">
                            <i class="bi bi-tag"></i>
                            ${category.name}
                        </div>
                        <div class="category-actions">
                            <button class="btn btn-sm btn-warning me-1" onclick="event.stopPropagation(); editCategory('${category.id}')" title="编辑">
                                <i class="bi bi-pencil"></i>
                            </button>
                            <button class="btn btn-sm btn-danger" onclick="event.stopPropagation(); confirmDeleteCategory('${category.id}')" title="删除">
                                <i class="bi bi-trash"></i>
                            </button>
                        </div>
                    `;
                    container.appendChild(categoryItem);
                });
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('加载三级分类失败:', error);
            container.innerHTML = `
                <div class="text-center text-danger">
                    加载失败
                </div>
            `;
        });
}

// 显示分类详情
function showCategoryDetail(id, name, level) {
    const container = document.getElementById('categoryDetail');
    
    CategoryAPI.getCategoryById(id)
        .then(response => {
            if (response.data.code === 200) {
                const category = response.data.data;
                
                container.innerHTML = `
                    <div class="row">
                        <div class="col-md-6">
                            <table class="table table-bordered">
                                <tr>
                                    <th width="30%">分类ID</th>
                                    <td>${category.id}</td>
                                </tr>
                                <tr>
                                    <th>分类名称</th>
                                    <td>${category.name}</td>
                                </tr>
                                <tr>
                                    <th>层级</th>
                                    <td>
                                        <span class="badge bg-primary">第 ${level} 级</span>
                                    </td>
                                </tr>
                                <tr>
                                    <th>父分类ID</th>
                                    <td>${category.parent_id || '-'}</td>
                                </tr>
                            </table>
                        </div>
                        <div class="col-md-6">
                            <table class="table table-bordered">
                                <tr>
                                    <th width="30%">描述</th>
                                    <td>${category.description || '-'}</td>
                                </tr>
                                <tr>
                                    <th>图片URL</th>
                                    <td>${category.picture || '-'}</td>
                                </tr>
                            </table>
                            ${category.picture ? `
                                <div class="text-center mt-3">
                                    <img src="${category.picture}" class="img-fluid rounded" alt="${category.name}" style="max-height: 200px;">
                                </div>
                            ` : ''}
                        </div>
                    </div>
                `;
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('获取分类详情失败:', error);
            container.innerHTML = `
                <div class="alert alert-danger">
                    获取分类详情失败
                </div>
            `;
        });
}

// 保存分类
function saveCategory() {
    const categoryData = {
        name: document.getElementById('categoryName').value,
        parent_id: document.getElementById('categoryParentId').value || null,
        description: document.getElementById('categoryDescription').value,
        picture: document.getElementById('categoryPicture').value
    };
    
    if (!categoryData.name) {
        Utils.showError('请填写分类名称');
        return;
    }
    
    const saveBtn = document.getElementById('saveCategoryBtn');
    Utils.showLoading(saveBtn);
    
    CategoryAPI.createCategory(categoryData)
        .then(response => {
            if (response.data.code === 201) {
                Utils.showSuccess('分类创建成功！分类ID: ' + response.data.data.id);
                
                const modal = bootstrap.Modal.getInstance(document.getElementById('addCategoryModal'));
                modal.hide();
                
                document.getElementById('addCategoryForm').reset();
                loadLevel1Categories();
            } else {
                Utils.showError(response.data.message);
            }
            Utils.hideLoading(saveBtn);
        })
        .catch(error => {
            console.error('创建分类失败:', error);
            Utils.showError(error.response?.data?.message || '创建分类失败');
            Utils.hideLoading(saveBtn);
        });
}

// 编辑分类
function editCategory(categoryId) {
    currentEditingCategoryId = categoryId;
    
    CategoryAPI.getCategoryById(categoryId)
        .then(response => {
            if (response.data.code === 200) {
                const category = response.data.data;
                
                document.getElementById('editCategoryId').value = category.id;
                document.getElementById('editCategoryName').value = category.name || '';
                document.getElementById('editCategoryParentId').value = category.parent_id || '';
                document.getElementById('editCategoryDescription').value = category.description || '';
                document.getElementById('editCategoryPicture').value = category.picture || '';
                
                new bootstrap.Modal(document.getElementById('editCategoryModal')).show();
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('获取分类详情失败:', error);
            Utils.showError('获取分类详情失败');
        });
}

// 更新分类
function updateCategory() {
    if (!currentEditingCategoryId) {
        Utils.showError('分类ID无效');
        return;
    }
    
    const categoryData = {
        name: document.getElementById('editCategoryName').value,
        parent_id: document.getElementById('editCategoryParentId').value || null,
        description: document.getElementById('editCategoryDescription').value,
        picture: document.getElementById('editCategoryPicture').value
    };
    
    if (!categoryData.name) {
        Utils.showError('请填写分类名称');
        return;
    }
    
    const updateBtn = document.getElementById('updateCategoryBtn');
    Utils.showLoading(updateBtn);
    
    CategoryAPI.updateCategory(currentEditingCategoryId, categoryData)
        .then(response => {
            if (response.data.code === 200) {
                Utils.showSuccess('分类更新成功！');
                
                const modal = bootstrap.Modal.getInstance(document.getElementById('editCategoryModal'));
                modal.hide();
                
                loadLevel1Categories();
                currentEditingCategoryId = null;
            } else {
                Utils.showError(response.data.message);
            }
            Utils.hideLoading(updateBtn);
        })
        .catch(error => {
            console.error('更新分类失败:', error);
            Utils.showError(error.response?.data?.message || '更新分类失败');
            Utils.hideLoading(updateBtn);
        });
}

// 确认删除分类
function confirmDeleteCategory(categoryId) {
    if (confirm('确定要删除这个分类吗？如果分类有子分类或关联产品，将无法删除。')) {
        deleteCategory(categoryId);
    }
}

// 删除分类
function deleteCategory(categoryId) {
    CategoryAPI.deleteCategory(categoryId)
        .then(response => {
            if (response.data.code === 200) {
                Utils.showSuccess('分类删除成功！');
                loadLevel1Categories();
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('删除分类失败:', error);
            const message = error.response?.data?.message || '删除分类失败';
            Utils.showError(message);
        });
}
