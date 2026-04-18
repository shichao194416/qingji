# 轻记 - 智能个人记账应用

一个功能完整的全栈智能个人记账网页应用，采用前后端分离架构。

## 技术栈

- **前端**: HTML + CSS + JavaScript + Tailwind CSS + ECharts
- **后端**: Python + Flask + Flask-SQLAlchemy + Flask-Login
- **数据库**: SQLite (开箱即用)

## 功能特性

### 1. 用户认证系统
- 用户注册/登录
- 登录状态保持
- 密码安全哈希存储

### 2. 记账核心功能
- 手动添加记账（收支类型、金额、日期、分类、备注）
- 微信/支付宝截图OCR识别（模拟）
- 账单列表展示、筛选、搜索
- 账单编辑、删除

### 3. 财务分析
- 支出分类饼图
- 月度收支趋势折线图
- 每日消费柱状图
- AI智能分析报告

### 4. 预算管理
- 设置月度总预算
- 分类子预算
- 实时进度条展示
- 超支红色警告

### 5. AI财务助手
- 仿微信聊天界面
- 智能问答
- 快捷提问功能
- 对话记录保存

### 6. 额外功能
- 深色/浅色模式切换
- 账单导出Excel/CSV
- 响应式布局（手机/电脑通用）

## 项目结构

```
qingji/
├── app.py              # Flask主程序
├── config.py           # 配置文件
├── models.py           # 数据库模型
├── routes.py           # API路由
├── requirements.txt    # 依赖列表
├── start.bat          # 启动脚本
├── README.md          # 说明文档
├── templates/         # HTML模板
│   ├── login.html
│   ├── register.html
│   ├── main.html
│   ├── analysis.html
│   ├── budget.html
│   └── ai.html
├── static/            # 静态资源
│   ├── css/
│   ├── js/
│   └── images/
├── instance/          # 数据库文件
└── uploads/          # 上传文件
```

## 快速开始

### 方式一：双击启动（推荐）

双击 `start.bat` 文件即可启动应用。

### 方式二：命令行启动

```bash
# 进入项目目录
cd qingji

# 安装依赖
pip install -r requirements.txt

# 启动应用
python app.py
```

### 访问应用

打开浏览器访问: http://127.0.0.1:5000

## 使用说明

1. **首次使用**：点击"立即注册"创建账号
2. **登录后**：进入记账首页，可以：
   - 查看今日/本月收支概览
   - 添加新的记账记录
   - 使用OCR识别功能（上传截图）
   - 查看和管理账单列表
   - 导出账单数据（CSV/JSON格式）
3. **财务分析**：查看图表和AI分析报告
4. **预算管理**：设置月度预算和分类预算
5. **AI助手**：与AI对话，查询财务信息

## 注意事项

- OCR功能为模拟实现，实际使用可集成百度/腾讯OCR API
- 数据存储在SQLite数据库中（instance/qingji.db）
- 建议定期备份数据库文件

## 许可证

MIT License