/**
 * 轻记 - 公共JavaScript文件
 * 包含工具函数、组件逻辑、API调用等
 */

// ==================== 全局配置 ====================
const CONFIG = {
    API_BASE: '/api',
    DATE_FORMAT: 'YYYY-MM-DD',
    CURRENCY: '¥',
    ITEMS_PER_PAGE: 10
};

// ==================== 工具函数 ====================

/**
 * 防抖函数
 * @param {Function} func - 要执行的函数
 * @param {number} wait - 等待时间（毫秒）
 */
function debounce(func, wait = 300) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

/**
 * 节流函数
 * @param {Function} func - 要执行的函数
 * @param {number} limit - 时间限制（毫秒）
 */
function throttle(func, limit = 300) {
    let inThrottle;
    return function(...args) {
        if (!inThrottle) {
            func.apply(this, args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, limit);
        }
    };
}

/**
 * 格式化金额
 * @param {number} amount - 金额
 * @param {boolean} showSign - 是否显示正负号
 */
function formatAmount(amount, showSign = false) {
    const formatted = Math.abs(amount).toFixed(2);
    if (showSign) {
        return amount >= 0 ? `+${formatted}` : `-${formatted}`;
    }
    return formatted;
}

/**
 * 格式化日期
 * @param {Date|string} date - 日期对象或字符串
 * @param {string} format - 格式类型
 */
function formatDate(date, format = 'full') {
    const d = new Date(date);
    const year = d.getFullYear();
    const month = String(d.getMonth() + 1).padStart(2, '0');
    const day = String(d.getDate()).padStart(2, '0');
    
    switch (format) {
        case 'full':
            return `${year}-${month}-${day}`;
        case 'short':
            return `${month}-${day}`;
        case 'chinese':
            return `${year}年${month}月${day}日`;
        default:
            return `${year}-${month}-${day}`;
    }
}

/**
 * 获取今天的日期字符串
 */
function getToday() {
    return new Date().toISOString().split('T')[0];
}

/**
 * 获取本月起始日期
 */
function getMonthStart() {
    const today = new Date();
    return new Date(today.getFullYear(), today.getMonth(), 1).toISOString().split('T')[0];
}

/**
 * 获取本月结束日期
 */
function getMonthEnd() {
    const today = new Date();
    return new Date(today.getFullYear(), today.getMonth() + 1, 0).toISOString().split('T')[0];
}

/**
 * 显示提示消息
 * @param {string} message - 消息内容
 * @param {string} type - 类型：success, error, warning, info
 */
function showToast(message, type = 'info') {
    // 创建toast元素
    const toast = document.createElement('div');
    toast.className = `toast toast-${type} fade-in`;
    toast.innerHTML = `
        <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'error' ? 'times-circle' : type === 'warning' ? 'exclamation-circle' : 'info-circle'}"></i>
        <span>${message}</span>
    `;
    
    // 添加样式
    toast.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 12px 20px;
        background: ${type === 'success' ? '#22c55e' : type === 'error' ? '#ef4444' : type === 'warning' ? '#f59e0b' : '#3b82f6'};
        color: white;
        border-radius: 12px;
        display: flex;
        align-items: center;
        gap: 8px;
        z-index: 1000;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    `;
    
    document.body.appendChild(toast);
    
    // 3秒后移除
    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(20px)';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

/**
 * 显示确认对话框
 * @param {string} message - 消息内容
 * @param {Function} onConfirm - 确认回调
 * @param {Function} onCancel - 取消回调
 */
function showConfirm(message, onConfirm, onCancel) {
    const overlay = document.createElement('div');
    overlay.className = 'modal-overlay active';
    overlay.innerHTML = `
        <div class="modal">
            <div class="modal-header">
                <h3 class="modal-title">确认操作</h3>
            </div>
            <div class="modal-body">
                <p>${message}</p>
            </div>
            <div class="modal-footer">
                <button class="btn btn-secondary" onclick="this.closest('.modal-overlay').querySelector('.cancel-btn').click()">取消</button>
                <button class="btn btn-primary confirm-btn">确认</button>
                <button class="btn btn-secondary cancel-btn" style="display:none">取消</button>
            </div>
        </div>
    `;
    
    document.body.appendChild(overlay);
    
    const confirmBtn = overlay.querySelector('.confirm-btn');
    const cancelBtn = overlay.querySelector('.cancel-btn');
    
    confirmBtn.addEventListener('click', () => {
        overlay.remove();
        if (onConfirm) onConfirm();
    });
    
    cancelBtn.addEventListener('click', () => {
        overlay.remove();
        if (onCancel) onCancel();
    });
    
    overlay.addEventListener('click', (e) => {
        if (e.target === overlay) {
            overlay.remove();
            if (onCancel) onCancel();
        }
    });
}

// ==================== API调用封装 ====================

/**
 * API请求封装
 * @param {string} endpoint - API端点
 * @param {Object} options - 请求选项
 */
async function apiRequest(endpoint, options = {}) {
    const defaultOptions = {
        headers: {
            'Content-Type': 'application/json'
        }
    };
    
    const mergedOptions = { ...defaultOptions, ...options };
    
    try {
        const response = await fetch(`${CONFIG.API_BASE}${endpoint}`, mergedOptions);
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.message || '请求失败');
        }
        
        return data;
    } catch (error) {
        console.error('API请求错误:', error);
        throw error;
    }
}

/**
 * 检查登录状态
 */
async function checkAuth() {
    try {
        const data = await apiRequest('/check_auth');
        if (!data.authenticated) {
            window.location.href = '/';
            return null;
        }
        return data.user;
    } catch (e) {
        window.location.href = '/';
        return null;
    }
}

/**
 * 用户登录
 * @param {string} username - 用户名
 * @param {string} password - 密码
 */
async function login(username, password) {
    return apiRequest('/login', {
        method: 'POST',
        body: JSON.stringify({ username, password })
    });
}

/**
 * 用户注册
 * @param {Object} data - 注册数据
 */
async function register(data) {
    return apiRequest('/register', {
        method: 'POST',
        body: JSON.stringify(data)
    });
}

/**
 * 用户退出登录
 */
async function logout() {
    try {
        await apiRequest('/logout', { method: 'POST' });
    } catch (e) {
        // 忽略错误
    }
    window.location.href = '/';
}

// ==================== 账单相关API ====================

/**
 * 获取账单列表
 * @param {Object} params - 查询参数
 */
async function getBills(params = {}) {
    const query = new URLSearchParams(params).toString();
    return apiRequest(`/bills?${query}`);
}

/**
 * 创建账单
 * @param {Object} data - 账单数据
 */
async function createBill(data) {
    return apiRequest('/bills', {
        method: 'POST',
        body: JSON.stringify(data)
    });
}

/**
 * 更新账单
 * @param {number} id - 账单ID
 * @param {Object} data - 账单数据
 */
async function updateBill(id, data) {
    return apiRequest(`/bills/${id}`, {
        method: 'PUT',
        body: JSON.stringify(data)
    });
}

/**
 * 删除账单
 * @param {number} id - 账单ID
 */
async function deleteBill(id) {
    return apiRequest(`/bills/${id}`, {
        method: 'DELETE'
    });
}

// ==================== 分类相关API ====================

/**
 * 获取分类列表
 * @param {string} type - 类型筛选
 */
async function getCategories(type = null) {
    const query = type ? `?type=${type}` : '';
    return apiRequest(`/categories${query}`);
}

// ==================== 统计相关API ====================

/**
 * 获取数据概览
 */
async function getOverview() {
    return apiRequest('/statistics/overview');
}

/**
 * 获取图表数据
 * @param {string} period - 时间周期
 */
async function getChartData(period = 'month') {
    return apiRequest(`/statistics/chart?period=${period}`);
}

// ==================== 预算相关API ====================

/**
 * 获取预算列表
 * @param {string} month - 月份
 */
async function getBudgets(month = null) {
    const query = month ? `?month=${month}` : '';
    return apiRequest(`/budgets${query}`);
}

/**
 * 创建/更新预算
 * @param {Object} data - 预算数据
 */
async function createBudget(data) {
    return apiRequest('/budgets', {
        method: 'POST',
        body: JSON.stringify(data)
    });
}

/**
 * 删除预算
 * @param {number} id - 预算ID
 */
async function deleteBudget(id) {
    return apiRequest(`/budgets/${id}`, {
        method: 'DELETE'
    });
}

// ==================== AI相关API ====================

/**
 * AI分析
 * @param {string} period - 时间周期
 */
async function aiAnalyze(period = 'month') {
    return apiRequest('/ai/analyze', {
        method: 'POST',
        body: JSON.stringify({ period })
    });
}

/**
 * AI对话
 * @param {string} message - 消息内容
 */
async function aiChat(message) {
    return apiRequest('/ai/chat', {
        method: 'POST',
        body: JSON.stringify({ message })
    });
}

/**
 * 获取对话记录
 * @param {number} limit - 数量限制
 */
async function getChats(limit = 50) {
    return apiRequest(`/ai/chats?limit=${limit}`);
}

/**
 * 清空对话记录
 */
async function clearChats() {
    return apiRequest('/ai/chats', {
        method: 'DELETE'
    });
}

// ==================== OCR相关API ====================

/**
 * OCR识别
 * @param {File} file - 图片文件
 */
async function ocrRecognize(file) {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await fetch(`${CONFIG.API_BASE}/ocr`, {
        method: 'POST',
        body: formData
    });
    
    return response.json();
}

// ==================== 导出相关API ====================

/**
 * 导出账单
 * @param {string} format - 格式类型
 * @param {Object} params - 查询参数
 */
async function exportBills(format = 'csv', params = {}) {
    const query = new URLSearchParams({ format, ...params }).toString();
    const response = await fetch(`${CONFIG.API_BASE}/export?${query}`);
    
    if (format === 'csv') {
        const blob = await response.blob();
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `轻记账单_${getToday()}.csv`;
        a.click();
        URL.revokeObjectURL(url);
    } else {
        const data = await response.json();
        const blob = new Blob([JSON.stringify(data.bills, null, 2)], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `轻记账单_${getToday()}.json`;
        a.click();
        URL.revokeObjectURL(url);
    }
}

// ==================== 用户设置API ====================

/**
 * 获取用户资料
 */
async function getProfile() {
    return apiRequest('/user/profile');
}

/**
 * 更新用户资料
 * @param {Object} data - 用户数据
 */
async function updateProfile(data) {
    return apiRequest('/user/profile', {
        method: 'PUT',
        body: JSON.stringify(data)
    });
}

/**
 * 修改密码
 * @param {Object} data - 密码数据
 */
async function changePassword(data) {
    return apiRequest('/user/password', {
        method: 'PUT',
        body: JSON.stringify(data)
    });
}

// ==================== 侧边栏组件 ====================

/**
 * 初始化侧边栏
 * @param {string} activePage - 当前页面标识
 */
function initSidebar(activePage) {
    const sidebar = document.getElementById('sidebar');
    if (!sidebar) return;
    
    // 设置当前页面高亮
    const navItems = sidebar.querySelectorAll('.sidebar-nav-item');
    navItems.forEach(item => {
        const href = item.getAttribute('href');
        if (href && href.includes(activePage)) {
            item.classList.add('active');
        } else {
            item.classList.remove('active');
        }
    });
    
    // 绑定切换按钮
    const toggleBtn = sidebar.querySelector('.sidebar-toggle-btn');
    if (toggleBtn) {
        toggleBtn.addEventListener('click', toggleSidebar);
    }
    
    // 绑定退出按钮
    const logoutBtn = sidebar.querySelector('.sidebar-logout-btn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', () => {
            showConfirm('确定要退出登录吗？', logout);
        });
    }
}

/**
 * 切换侧边栏展开/收起
 */
function toggleSidebar() {
    const sidebar = document.getElementById('sidebar');
    const mainContent = document.getElementById('mainContent');
    
    if (!sidebar || !mainContent) return;
    
    sidebar.classList.toggle('sidebar-collapsed');
    
    if (sidebar.classList.contains('sidebar-collapsed')) {
        mainContent.style.marginLeft = '80px';
    } else {
        mainContent.style.marginLeft = '256px';
    }
}

/**
 * 移动端显示侧边栏
 */
function showMobileSidebar() {
    const sidebar = document.getElementById('sidebar');
    if (sidebar) {
        sidebar.classList.add('open');
        sidebar.style.left = '0';
        sidebar.style.width = '256px';
    }
}

/**
 * 移动端隐藏侧边栏
 */
function hideMobileSidebar() {
    const sidebar = document.getElementById('sidebar');
    if (sidebar) {
        sidebar.classList.remove('open');
        sidebar.style.left = '-100%';
    }
}

// ==================== 主题切换 ====================

/**
 * 初始化主题
 */
async function initTheme() {
    try {
        const user = await checkAuth();
        if (user && user.theme === 'dark') {
            document.documentElement.classList.add('dark');
            document.body.classList.add('dark');
            updateThemeIcon(true);
        }
    } catch (e) {
        // 忽略错误
    }
}

/**
 * 切换主题
 */
async function toggleTheme() {
    const isDark = document.body.classList.toggle('dark');
    if (isDark) {
        document.documentElement.classList.add('dark');
    } else {
        document.documentElement.classList.remove('dark');
    }
    updateThemeIcon(isDark);
    
    try {
        await updateProfile({ theme: isDark ? 'dark' : 'light' });
    } catch (e) {
        // 忽略错误
    }
}

/**
 * 更新主题图标
 * @param {boolean} isDark - 是否为深色模式
 */
function updateThemeIcon(isDark) {
    const icon = document.getElementById('themeIcon');
    if (icon) {
        icon.className = isDark ? 'fas fa-sun' : 'fas fa-moon';
    }
}

// ==================== 弹窗管理 ====================

/**
 * 显示弹窗
 * @param {string} modalId - 弹窗ID
 */
function showModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.remove('hidden');
        modal.classList.add('active');
    }
}

/**
 * 隐藏弹窗
 * @param {string} modalId - 弹窗ID
 */
function hideModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.add('hidden');
        modal.classList.remove('active');
    }
}

// ==================== 表单处理 ====================

/**
 * 设置表单加载状态
 * @param {HTMLFormElement} form - 表单元素
 * @param {boolean} isLoading - 是否加载中
 * @param {string} loadingText - 加载文本
 */
function setFormLoading(form, isLoading, loadingText = '处理中...') {
    const submitBtn = form.querySelector('[type="submit"]');
    if (submitBtn) {
        submitBtn.disabled = isLoading;
        if (isLoading) {
            submitBtn.dataset.originalText = submitBtn.innerHTML;
            submitBtn.innerHTML = `<i class="fas fa-spinner fa-spin mr-2"></i>${loadingText}`;
        } else {
            submitBtn.innerHTML = submitBtn.dataset.originalText || '提交';
        }
    }
}

/**
 * 获取表单数据
 * @param {HTMLFormElement} form - 表单元素
 */
function getFormData(form) {
    const formData = new FormData(form);
    const data = {};
    
    for (const [key, value] of formData.entries()) {
        data[key] = value;
    }
    
    return data;
}

// ==================== 分页组件 ====================

/**
 * 渲染分页
 * @param {number} totalPages - 总页数
 * @param {number} currentPage - 当前页
 * @param {Function} onPageChange - 页面切换回调
 */
function renderPagination(totalPages, currentPage, onPageChange) {
    const container = document.getElementById('pagination');
    if (!container || totalPages <= 1) {
        if (container) container.innerHTML = '';
        return;
    }
    
    let html = '';
    
    // 上一页
    if (currentPage > 1) {
        html += `<button class="pagination-btn" onclick="${onPageChange.name}(${currentPage - 1})">
            <i class="fas fa-chevron-left"></i>
        </button>`;
    }
    
    // 页码
    const startPage = Math.max(1, currentPage - 2);
    const endPage = Math.min(totalPages, currentPage + 2);
    
    for (let i = startPage; i <= endPage; i++) {
        html += `<button class="pagination-btn ${i === currentPage ? 'active' : ''}" onclick="${onPageChange.name}(${i})">${i}</button>`;
    }
    
    // 下一页
    if (currentPage < totalPages) {
        html += `<button class="pagination-btn" onclick="${onPageChange.name}(${currentPage + 1})">
            <i class="fas fa-chevron-right"></i>
        </button>`;
    }
    
    container.innerHTML = html;
}

// ==================== 文件上传 ====================

/**
 * 初始化文件上传区域
 * @param {string} uploadAreaId - 上传区域ID
 * @param {string} inputId - 文件输入ID
 * @param {Function} onFileSelect - 文件选择回调
 */
function initUploadArea(uploadAreaId, inputId, onFileSelect) {
    const uploadArea = document.getElementById(uploadAreaId);
    const fileInput = document.getElementById(inputId);
    
    if (!uploadArea || !fileInput) return;
    
    uploadArea.addEventListener('click', () => fileInput.click());
    
    fileInput.addEventListener('change', (e) => {
        const file = e.target.files[0];
        if (file) {
            onFileSelect(file);
        }
    });
    
    // 拖拽上传
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });
    
    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
    });
    
    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        
        const file = e.dataTransfer.files[0];
        if (file) {
            onFileSelect(file);
        }
    });
}

// ==================== 图表配置 ====================

/**
 * 获取图表颜色数组
 */
function getChartColors() {
    return ['#6366f1', '#8b5cf6', '#ec4899', '#f59e0b', '#10b981', '#3b82f6', '#ef4444', '#14b8a6', '#f97316', '#84cc16'];
}

/**
 * 获取饼图配置
 * @param {Array} data - 数据数组
 */
function getPieChartOption(data) {
    const colors = getChartColors();
    
    return {
        tooltip: {
            trigger: 'item',
            formatter: '{b}: ¥{c} ({d}%)'
        },
        legend: {
            orient: 'vertical',
            right: 10,
            top: 'center'
        },
        series: [{
            type: 'pie',
            radius: ['40%', '70%'],
            avoidLabelOverlap: false,
            itemStyle: {
                borderRadius: 10,
                borderColor: '#fff',
                borderWidth: 2
            },
            label: {
                show: false
            },
            emphasis: {
                label: {
                    show: true,
                    fontSize: 14,
                    fontWeight: 'bold'
                }
            },
            data: data.map((item, index) => ({
                value: item.value,
                name: item.name,
                itemStyle: {
                    color: colors[index % colors.length]
                }
            }))
        }]
    };
}

/**
 * 获取折线图配置
 * @param {Array} data - 数据数组
 */
function getLineChartOption(data) {
    return {
        tooltip: {
            trigger: 'axis',
            axisPointer: { type: 'cross' }
        },
        legend: {
            data: ['收入', '支出'],
            bottom: 0
        },
        grid: {
            left: '3%',
            right: '4%',
            bottom: '15%',
            containLabel: true
        },
        xAxis: {
            type: 'category',
            data: data.map(d => d.month),
            axisLine: { lineStyle: { color: '#e5e7eb' } },
            axisLabel: { color: '#6b7280' }
        },
        yAxis: {
            type: 'value',
            axisLine: { show: false },
            axisLabel: { color: '#6b7280' },
            splitLine: { lineStyle: { color: '#f3f4f6' } }
        },
        series: [
            {
                name: '收入',
                type: 'line',
                data: data.map(d => d.income),
                smooth: true,
                itemStyle: { color: '#22c55e' },
                areaStyle: {
                    color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                        { offset: 0, color: 'rgba(34, 197, 94, 0.3)' },
                        { offset: 1, color: 'rgba(34, 197, 94, 0.05)' }
                    ])
                }
            },
            {
                name: '支出',
                type: 'line',
                data: data.map(d => d.expense),
                smooth: true,
                itemStyle: { color: '#ef4444' },
                areaStyle: {
                    color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                        { offset: 0, color: 'rgba(239, 68, 68, 0.3)' },
                        { offset: 1, color: 'rgba(239, 68, 68, 0.05)' }
                    ])
                }
            }
        ]
    };
}

/**
 * 获取柱状图配置
 * @param {Array} data - 数据数组
 */
function getBarChartOption(data) {
    return {
        tooltip: {
            trigger: 'axis',
            axisPointer: { type: 'shadow' }
        },
        grid: {
            left: '3%',
            right: '4%',
            bottom: '3%',
            containLabel: true
        },
        xAxis: {
            type: 'category',
            data: data.map(d => d.date.slice(5)),
            axisLine: { lineStyle: { color: '#e5e7eb' } },
            axisLabel: { color: '#6b7280', rotate: 45 }
        },
        yAxis: {
            type: 'value',
            axisLine: { show: false },
            axisLabel: { color: '#6b7280' },
            splitLine: { lineStyle: { color: '#f3f4f6' } }
        },
        series: [{
            type: 'bar',
            data: data.map(d => ({
                value: d.amount,
                itemStyle: {
                    color: d.amount > 500 ? '#ef4444' : d.amount > 200 ? '#f59e0b' : '#22c55e'
                }
            })),
            barWidth: '60%'
        }]
    };
}

// ==================== 移动端适配 ====================

/**
 * 检测是否为移动设备
 */
function isMobile() {
    return window.innerWidth <= 768;
}

/**
 * 初始化移动端菜单
 */
function initMobileMenu() {
    if (!isMobile()) return;
    
    // 创建移动端菜单按钮
    const menuBtn = document.createElement('button');
    menuBtn.className = 'mobile-menu-btn';
    menuBtn.innerHTML = '<i class="fas fa-bars"></i>';
    menuBtn.style.cssText = `
        position: fixed;
        top: 1rem;
        left: 1rem;
        z-index: 90;
        padding: 0.75rem;
        background: white;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        cursor: pointer;
    `;
    
    menuBtn.addEventListener('click', showMobileSidebar);
    
    document.body.appendChild(menuBtn);
    
    // 点击遮罩关闭侧边栏
    const sidebar = document.getElementById('sidebar');
    if (sidebar) {
        sidebar.addEventListener('click', (e) => {
            if (e.target === sidebar) {
                hideMobileSidebar();
            }
        });
    }
}

// ==================== 页面初始化 ====================

/**
 * 页面初始化通用函数
 * @param {string} activePage - 当前页面标识
 */
async function initPage(activePage) {
    // 检查登录状态
    const user = await checkAuth();
    if (!user) return;
    
    // 显示用户名
    const usernameEl = document.getElementById('username');
    if (usernameEl) {
        usernameEl.textContent = user.username;
    }
    
    // 初始化主题
    if (user.theme === 'dark') {
        document.body.classList.add('dark');
        updateThemeIcon(true);
    }
    
    // 初始化侧边栏
    initSidebar(activePage);
    
    // 初始化移动端菜单
    initMobileMenu();
    
    // 绑定主题切换按钮
    const themeBtn = document.getElementById('themeToggleBtn');
    if (themeBtn) {
        themeBtn.addEventListener('click', toggleTheme);
    }
}

// ==================== 导出全局函数 ====================
window.CONFIG = CONFIG;
window.debounce = debounce;
window.throttle = throttle;
window.formatAmount = formatAmount;
window.formatDate = formatDate;
window.getToday = getToday;
window.getMonthStart = getMonthStart;
window.getMonthEnd = getMonthEnd;
window.showToast = showToast;
window.showConfirm = showConfirm;
window.apiRequest = apiRequest;
window.checkAuth = checkAuth;
window.login = login;
window.register = register;
window.logout = logout;
window.getBills = getBills;
window.createBill = createBill;
window.updateBill = updateBill;
window.deleteBill = deleteBill;
window.getCategories = getCategories;
window.getOverview = getOverview;
window.getChartData = getChartData;
window.getBudgets = getBudgets;
window.createBudget = createBudget;
window.deleteBudget = deleteBudget;
window.aiAnalyze = aiAnalyze;
window.aiChat = aiChat;
window.getChats = getChats;
window.clearChats = clearChats;
window.ocrRecognize = ocrRecognize;
window.exportBills = exportBills;
window.getProfile = getProfile;
window.updateProfile = updateProfile;
window.changePassword = changePassword;
window.initSidebar = initSidebar;
window.toggleSidebar = toggleSidebar;
window.showMobileSidebar = showMobileSidebar;
window.hideMobileSidebar = hideMobileSidebar;
window.initTheme = initTheme;
window.toggleTheme = toggleTheme;
window.updateThemeIcon = updateThemeIcon;
window.showModal = showModal;
window.hideModal = hideModal;
window.setFormLoading = setFormLoading;
window.getFormData = getFormData;
window.renderPagination = renderPagination;
window.initUploadArea = initUploadArea;
window.getChartColors = getChartColors;
window.getPieChartOption = getPieChartOption;
window.getLineChartOption = getLineChartOption;
window.getBarChartOption = getBarChartOption;
window.isMobile = isMobile;
window.initMobileMenu = initMobileMenu;
window.initPage = initPage;