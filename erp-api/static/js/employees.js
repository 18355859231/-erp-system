// 员工相关API
const EmployeeAPI = {
    // 创建员工
    createEmployee(data) {
        return axios.post('/api/employees', data);
    },
    
    // 获取员工列表
    listEmployees(limit = 1000, offset = 0) {
        return axios.get('/api/employees', { params: { limit, offset } });
    },
    
    // 获取员工详情
    getEmployee(id) {
        return axios.get(`/api/employees/${id}`);
    },
    
    // 更新员工
    updateEmployee(id, data) {
        return axios.put(`/api/employees/${id}`, data);
    },
    
    // 删除员工
    deleteEmployee(id) {
        return axios.delete(`/api/employees/${id}`);
    }
};

// 全局变量
let currentPage = 1;
let pageSize = 50;
let totalEmployees = 0;
let currentEditingEmployeeId = null;

// 页面加载时加载员工列表
document.addEventListener('DOMContentLoaded', function() {
    loadEmployees();
    
    // 保存员工按钮
    document.getElementById('saveEmployeeBtn')?.addEventListener('click', saveEmployee);
    
    // 更新员工按钮
    document.getElementById('updateEmployeeBtn')?.addEventListener('click', updateEmployee);
});

// 加载员工列表
function loadEmployees(page = 1) {
    currentPage = page;
    const offset = (page - 1) * pageSize;
    
    const tbody = document.getElementById('employeesTable');
    tbody.innerHTML = `
        <tr>
            <td colspan="7" class="text-center">
                <div class="spinner-border text-primary" role="status">
                    <span class="visually-hidden">加载中...</span>
                </div>
            </td>
        </tr>
    `;
    
    EmployeeAPI.listEmployees(pageSize, offset)
        .then(response => {
            if (response.data.code === 200) {
                const result = response.data.data;
                const employees = result.data || result;
                totalEmployees = result.total || employees.length;
                
                if (employees.length === 0) {
                    tbody.innerHTML = `
                        <tr>
                            <td colspan="7" class="text-center text-muted py-4">
                                <i class="bi bi-inbox" style="font-size: 2rem;"></i>
                                <p class="mt-2">暂无员工数据</p>
                            </td>
                        </tr>
                    `;
                    updateEmployeePagination(0);
                    return;
                }
                
                tbody.innerHTML = '';
                employees.forEach(employee => {
                    const row = document.createElement('tr');
                    row.innerHTML = `
                        <td>${employee.id}</td>
                        <td>${employee.name || '-'}</td>
                        <td>${employee.title || '-'}</td>
                        <td>${employee.gender || '-'}</td>
                        <td>${employee.region || '-'}</td>
                        <td>${employee.phone || '-'}</td>
                        <td>
                            <button class="btn btn-sm btn-info me-1" onclick="viewEmployee('${employee.id}')" title="查看">
                                <i class="bi bi-eye"></i>
                            </button>
                            <button class="btn btn-sm btn-warning me-1" onclick="editEmployee('${employee.id}')" title="编辑">
                                <i class="bi bi-pencil"></i>
                            </button>
                            <button class="btn btn-sm btn-danger" onclick="confirmDeleteEmployee('${employee.id}')" title="删除">
                                <i class="bi bi-trash"></i>
                            </button>
                        </td>
                    `;
                    tbody.appendChild(row);
                });
                
                updateEmployeePagination(employees.length);
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('加载员工列表失败:', error);
            tbody.innerHTML = `
                <tr>
                    <td colspan="7" class="text-center text-danger">
                        加载失败，请刷新页面重试
                    </td>
                </tr>
            `;
        });
}

// 更新分页信息
function updateEmployeePagination(itemCount) {
    const totalPages = Math.ceil(totalEmployees / pageSize);
    
    const paginationInfo = document.getElementById('employeePaginationInfo');
    if (paginationInfo) {
        const start = (currentPage - 1) * pageSize + 1;
        const end = Math.min(start + itemCount - 1, totalEmployees);
        paginationInfo.textContent = `显示 ${start}-${end} 条，共 ${totalEmployees} 条`;
    }
    
    const paginationContainer = document.getElementById('employeePaginationContainer');
    if (paginationContainer) {
        let paginationHTML = '<nav><ul class="pagination justify-content-center mb-0">';
        
        paginationHTML += `
            <li class="page-item ${currentPage === 1 ? 'disabled' : ''}">
                <a class="page-link" href="#" onclick="loadEmployees(${currentPage - 1}); return false;">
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
                    <a class="page-link" href="#" onclick="loadEmployees(1); return false;">1</a>
                </li>
            `;
            if (startPage > 2) {
                paginationHTML += '<li class="page-item disabled"><span class="page-link">...</span></li>';
            }
        }
        
        for (let i = startPage; i <= endPage; i++) {
            paginationHTML += `
                <li class="page-item ${i === currentPage ? 'active' : ''}">
                    <a class="page-link" href="#" onclick="loadEmployees(${i}); return false;">${i}</a>
                </li>
            `;
        }
        
        if (endPage < totalPages) {
            if (endPage < totalPages - 1) {
                paginationHTML += '<li class="page-item disabled"><span class="page-link">...</span></li>';
            }
            paginationHTML += `
                <li class="page-item">
                    <a class="page-link" href="#" onclick="loadEmployees(${totalPages}); return false;">${totalPages}</a>
                </li>
            `;
        }
        
        paginationHTML += `
            <li class="page-item ${currentPage === totalPages || totalPages === 0 ? 'disabled' : ''}">
                <a class="page-link" href="#" onclick="loadEmployees(${currentPage + 1}); return false;">
                    下一页 <i class="bi bi-chevron-right"></i>
                </a>
            </li>
        `;
        
        paginationHTML += '</ul></nav>';
        paginationContainer.innerHTML = paginationHTML;
    }
}

// 查看员工详情
function viewEmployee(employeeId) {
    EmployeeAPI.getEmployee(employeeId)
        .then(response => {
            if (response.data.code === 200) {
                const employee = response.data.data;
                
                // 填充员工基本信息
                document.getElementById('detailEmployeeId').textContent = employee.id;
                document.getElementById('detailEmployeeName').textContent = employee.name || '-';
                document.getElementById('detailTitle').textContent = employee.title || '-';
                document.getElementById('detailGender').textContent = employee.gender || '-';
                
                // 填充其他信息
                document.getElementById('detailBirthDate').textContent = employee.birth_date || '-';
                document.getElementById('detailHireDate').textContent = employee.hire_date || '-';
                document.getElementById('detailRegion').textContent = employee.region || '-';
                document.getElementById('detailPhone').textContent = employee.phone || '-';
                
                // 显示模态框
                new bootstrap.Modal(document.getElementById('employeeDetailModal')).show();
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('获取员工详情失败:', error);
            Utils.showError('获取员工详情失败');
        });
}

// 保存员工
function saveEmployee() {
    const employeeData = {
        name: document.getElementById('employeeName').value,
        title: document.getElementById('employeeTitle').value,
        gender: document.getElementById('employeeGender').value,
        region: document.getElementById('employeeRegion').value,
        phone: document.getElementById('employeePhone').value
    };
    
    // 验证必填字段
    if (!employeeData.name || !employeeData.title) {
        Utils.showError('请填写姓名和职位');
        return;
    }
    
    const saveBtn = document.getElementById('saveEmployeeBtn');
    Utils.showLoading(saveBtn);
    
    EmployeeAPI.createEmployee(employeeData)
        .then(response => {
            if (response.data.code === 201) {
                Utils.showSuccess('员工创建成功！员工ID: ' + response.data.data.id);
                
                const modal = bootstrap.Modal.getInstance(document.getElementById('addEmployeeModal'));
                modal.hide();
                
                document.getElementById('addEmployeeForm').reset();
                loadEmployees(currentPage);
            } else {
                Utils.showError(response.data.message);
            }
            Utils.hideLoading(saveBtn);
        })
        .catch(error => {
            console.error('创建员工失败:', error);
            Utils.showError('创建员工失败，请先登录');
            Utils.hideLoading(saveBtn);
        });
}

// 编辑员工
function editEmployee(employeeId) {
    currentEditingEmployeeId = employeeId;
    
    EmployeeAPI.getEmployee(employeeId)
        .then(response => {
            if (response.data.code === 200) {
                const employee = response.data.data;
                
                document.getElementById('editEmployeeId').value = employee.id;
                document.getElementById('editEmployeeName').value = employee.name || '';
                document.getElementById('editEmployeeTitle').value = employee.title || '';
                document.getElementById('editEmployeeGender').value = employee.gender || '';
                document.getElementById('editEmployeeRegion').value = employee.region || '';
                document.getElementById('editEmployeePhone').value = employee.phone || '';
                
                new bootstrap.Modal(document.getElementById('editEmployeeModal')).show();
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('获取员工详情失败:', error);
            Utils.showError('获取员工详情失败');
        });
}

// 更新员工
function updateEmployee() {
    if (!currentEditingEmployeeId) {
        Utils.showError('员工ID无效');
        return;
    }
    
    const employeeData = {
        name: document.getElementById('editEmployeeName').value,
        title: document.getElementById('editEmployeeTitle').value,
        gender: document.getElementById('editEmployeeGender').value,
        region: document.getElementById('editEmployeeRegion').value,
        phone: document.getElementById('editEmployeePhone').value
    };
    
    if (!employeeData.name || !employeeData.title) {
        Utils.showError('请填写姓名和职位');
        return;
    }
    
    const updateBtn = document.getElementById('updateEmployeeBtn');
    Utils.showLoading(updateBtn);
    
    EmployeeAPI.updateEmployee(currentEditingEmployeeId, employeeData)
        .then(response => {
            if (response.data.code === 200) {
                Utils.showSuccess('员工更新成功！');
                
                const modal = bootstrap.Modal.getInstance(document.getElementById('editEmployeeModal'));
                modal.hide();
                
                loadEmployees(currentPage);
                currentEditingEmployeeId = null;
            } else {
                Utils.showError(response.data.message);
            }
            Utils.hideLoading(updateBtn);
        })
        .catch(error => {
            console.error('更新员工失败:', error);
            Utils.showError(error.response?.data?.message || '更新员工失败');
            Utils.hideLoading(updateBtn);
        });
}

// 确认删除员工
function confirmDeleteEmployee(employeeId) {
    if (confirm('确定要删除这个员工吗？如果员工有关联订单，将无法删除。')) {
        deleteEmployee(employeeId);
    }
}

// 删除员工
function deleteEmployee(employeeId) {
    EmployeeAPI.deleteEmployee(employeeId)
        .then(response => {
            if (response.data.code === 200) {
                Utils.showSuccess('员工删除成功！');
                loadEmployees(currentPage);
            } else {
                Utils.showError(response.data.message);
            }
        })
        .catch(error => {
            console.error('删除员工失败:', error);
            const message = error.response?.data?.message || '删除员工失败';
            Utils.showError(message);
        });
}
