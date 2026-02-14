// 仪表板数据加载
document.addEventListener('DOMContentLoaded', function() {
    loadDashboardData();
});

function loadDashboardData() {
    // 加载统计数据
    loadStatistics();
    // 加载最近订单
    loadRecentOrders();
}

function loadStatistics() {
    // 这里可以调用后端统计接口，暂时使用模拟数据
    document.getElementById('totalProducts').textContent = '156';
    document.getElementById('totalOrders').textContent = '89';
    document.getElementById('totalCustomers').textContent = '45';
    document.getElementById('lowStockProducts').textContent = '12';
}

function loadRecentOrders() {
    // 暂时显示空状态
    const tbody = document.getElementById('recentOrdersTable');
    tbody.innerHTML = `
        <tr>
            <td colspan="5" class="text-center text-muted py-4">
                <i class="bi bi-inbox" style="font-size: 2rem;"></i>
                <p class="mt-2">暂无订单数据</p>
                <a href="orders.html" class="btn btn-sm btn-primary">创建第一个订单</a>
            </td>
        </tr>
    `;
}
