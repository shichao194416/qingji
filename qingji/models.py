"""
轻记 - 数据库模型定义
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
import re

# 初始化SQLAlchemy
db = SQLAlchemy()

# 数据库约束验证器
def validate_email(email):
    """验证邮箱格式"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_username(username):
    """验证用户名格式"""
    if not username or len(username) < 3 or len(username) > 20:
        return False
    pattern = r'^[a-zA-Z0-9_]+$'
    return re.match(pattern, username) is not None


def validate_amount(amount):
    """验证金额格式"""
    if amount is None:
        return False
    if not isinstance(amount, (int, float)):
        return False
    return amount > 0


class User(UserMixin, db.Model):
    """用户模型"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    avatar = db.Column(db.String(255), default='/static/images/default-avatar.svg')
    theme = db.Column(db.String(20), default='light')  # light/dark
    phone = db.Column(db.String(20))  # 手机号
    status = db.Column(db.String(20), default='active')  # active/inactive/banned
    last_login = db.Column(db.DateTime)  # 最后登录时间
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关联关系
    bills = db.relationship('Bill', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    budgets = db.relationship('Budget', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    budget_config = db.relationship('BudgetConfig', backref='user', uselist=False, cascade='all, delete-orphan')
    chats = db.relationship('Chat', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    categories = db.relationship('Category', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    fixed_bills = db.relationship('FixedBill', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    user_settings = db.relationship('UserSettings', backref='user', uselist=False, cascade='all, delete-orphan')
    notifications = db.relationship('Notification', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    data_statistics = db.relationship('DataStatistics', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    data_backups = db.relationship('DataBackup', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    audit_logs = db.relationship('AuditLog', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    
    def set_password(self, password):
        """设置密码哈希"""
        if len(password) < 6:
            raise ValueError('密码长度不能少于6位')
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """验证密码"""
        return check_password_hash(self.password_hash, password)
    
    def is_active(self):
        """检查用户是否激活"""
        return self.status == 'active'
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'avatar': self.avatar,
            'theme': self.theme,
            'phone': self.phone,
            'status': self.status,
            'last_login': self.last_login.isoformat() if self.last_login else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<User {self.username}>'


class Category(db.Model):
    """分类模型"""
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    name = db.Column(db.String(50), nullable=False)
    type = db.Column(db.String(20), nullable=False)  # expense/income
    icon = db.Column(db.String(50), default='tag')
    color = db.Column(db.String(20), default='#6366f1')
    is_default = db.Column(db.Boolean, default=False)
    sort_order = db.Column(db.Integer, default=0)  # 排序顺序
    is_active = db.Column(db.Boolean, default=True)  # 是否激活
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关联关系
    bills = db.relationship('Bill', backref='category', lazy='dynamic')
    fixed_bills = db.relationship('FixedBill', back_populates='category', lazy='dynamic')
    
    # 唯一约束：同一用户的同一类型下分类名唯一
    __table_args__ = (
        db.UniqueConstraint('user_id', 'name', 'type', name='uq_user_category_name_type'),
        db.Index('idx_category_user_type', 'user_id', 'type'),
    )
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'type': self.type,
            'icon': self.icon,
            'color': self.color,
            'is_default': self.is_default,
            'sort_order': self.sort_order,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<Category {self.name}>'


class Bill(db.Model):
    """账单模型"""
    __tablename__ = 'bills'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    amount = db.Column(db.Float, nullable=False)
    type = db.Column(db.String(20), nullable=False)  # expense/income
    date = db.Column(db.Date, nullable=False, index=True)
    description = db.Column(db.String(255))
    notes = db.Column(db.Text)
    payment_method = db.Column(db.String(50))  # 支付方式
    source_image = db.Column(db.String(255))  # OCR来源图片
    location = db.Column(db.String(100))  # 消费地点
    tags = db.Column(db.String(255))  # 标签，多个标签用逗号分隔
    is_recurring = db.Column(db.Boolean, default=False)  # 是否为定期账单
    recurring_id = db.Column(db.Integer, db.ForeignKey('fixed_bills.id'), nullable=True)  # 关联的定期账单ID
    is_deleted = db.Column(db.Boolean, default=False)  # 软删除标记
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 索引优化
    __table_args__ = (
        db.Index('idx_bill_user_date', 'user_id', 'date'),
        db.Index('idx_bill_user_type_date', 'user_id', 'type', 'date'),
        db.Index('idx_bill_category', 'category_id'),
        db.Index('idx_bill_deleted', 'is_deleted'),
    )
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'category_id': self.category_id,
            'category_name': self.category.name if self.category else None,
            'amount': self.amount,
            'type': self.type,
            'date': self.date.isoformat() if self.date else None,
            'description': self.description,
            'notes': self.notes,
            'payment_method': self.payment_method,
            'source_image': self.source_image,
            'location': self.location,
            'tags': self.tags,
            'is_recurring': self.is_recurring,
            'recurring_id': self.recurring_id,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<Bill {self.id}: {self.type} {self.amount}>'


class Budget(db.Model):
    """预算模型 - 月度总预算"""
    __tablename__ = 'budgets'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    year = db.Column(db.Integer, nullable=False)
    month = db.Column(db.Integer, nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    is_active = db.Column(db.Boolean, default=True)  # 是否激活
    notes = db.Column(db.String(255))  # 预算备注
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 唯一约束：同一用户每年每月只有一个预算
    __table_args__ = (
        db.UniqueConstraint('user_id', 'year', 'month', name='uq_user_budget_year_month'),
        db.Index('idx_budget_user_year_month', 'user_id', 'year', 'month'),
    )
    
    def get_spent(self):
        """获取已花费金额"""
        from sqlalchemy import func
        from datetime import date
        
        # 构建日期范围
        start_date = date(self.year, self.month, 1)
        if self.month == 12:
            end_date = date(self.year + 1, 1, 1)
        else:
            end_date = date(self.year, self.month + 1, 1)
        
        # 查询支出（排除已删除的）
        result = Bill.query.filter(
            Bill.user_id == self.user_id,
            Bill.type == 'expense',
            Bill.date >= start_date,
            Bill.date < end_date,
            Bill.is_deleted == False
        ).with_entities(func.sum(Bill.amount)).scalar()
        
        return result or 0
    
    def get_remaining(self):
        """获取剩余预算"""
        return self.total_amount - self.get_spent()
    
    def get_usage_percentage(self):
        """获取使用百分比"""
        spent = self.get_spent()
        if self.total_amount <= 0:
            return 0
        return min(100, round(spent / self.total_amount * 100, 1))
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'year': self.year,
            'month': self.month,
            'total_amount': self.total_amount,
            'spent': self.get_spent(),
            'remaining': self.get_remaining(),
            'usage_percentage': self.get_usage_percentage(),
            'is_over_budget': self.get_spent() > self.total_amount,
            'is_active': self.is_active,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<Budget {self.year}-{self.month}: {self.total_amount}>'


class Chat(db.Model):
    """AI对话记录模型"""
    __tablename__ = 'chats'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    role = db.Column(db.String(20), nullable=False)  # user/assistant
    content = db.Column(db.Text, nullable=False)
    tokens_used = db.Column(db.Integer, default=0)  # 使用的token数量
    model_version = db.Column(db.String(50))  # AI模型版本
    is_favorite = db.Column(db.Boolean, default=False)  # 是否收藏
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # 索引优化
    __table_args__ = (
        db.Index('idx_chat_user_created', 'user_id', 'created_at'),
        db.Index('idx_chat_favorite', 'user_id', 'is_favorite'),
    )
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'role': self.role,
            'content': self.content,
            'tokens_used': self.tokens_used,
            'model_version': self.model_version,
            'is_favorite': self.is_favorite,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<Chat {self.id}: {self.role}>'


# 初始化默认分类
def init_default_categories(user_id):
    """为用户初始化默认分类"""
    default_expense = [
        ('餐饮', 'utensils', '#f59e0b'),
        ('交通', 'car', '#3b82f6'),
        ('购物', 'shopping-bag', '#ec4899'),
        ('娱乐', 'gamepad-2', '#8b5cf6'),
        ('居住', 'home', '#10b981'),
        ('医疗', 'heart-pulse', '#ef4444'),
        ('教育', 'book-open', '#06b6d4'),
        ('通讯', 'smartphone', '#6366f1'),
        ('旅行', 'plane', '#14b8a6'),
        ('其他', 'more-horizontal', '#64748b')
    ]
    
    default_income = [
        ('工资', 'briefcase', '#22c55e'),
        ('奖金', 'gift', '#eab308'),
        ('兼职', 'clock', '#3b82f6'),
        ('投资', 'trending-up', '#10b981'),
        ('退款', 'rotate-ccw', '#6366f1'),
        ('红包', 'wallet', '#ef4444'),
        ('其他', 'more-horizontal', '#64748b')
    ]
    
    categories = []
    
    for name, icon, color in default_expense:
        cat = Category(
            user_id=user_id,
            name=name,
            type='expense',
            icon=icon,
            color=color,
            is_default=True
        )
        categories.append(cat)
    
    for name, icon, color in default_income:
        cat = Category(
            user_id=user_id,
            name=name,
            type='income',
            icon=icon,
            color=color,
            is_default=True
        )
        categories.append(cat)
    
    return categories


class FixedBill(db.Model):
    """固定收入和固定支出模型"""
    __tablename__ = 'fixed_bills'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    name = db.Column(db.String(100), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    type = db.Column(db.String(20), nullable=False)  # income/expense
    cycle = db.Column(db.String(20), nullable=False)  # daily/weekly/monthly/yearly
    day_of_month = db.Column(db.Integer)  # 每月几号
    day_of_week = db.Column(db.Integer)  # 每周几（0-6，0为周日）
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date)
    is_active = db.Column(db.Boolean, default=True)
    last_generated_date = db.Column(db.Date)  # 最后一次生成账单的日期
    notes = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    category = db.relationship('Category', foreign_keys=[category_id], back_populates='fixed_bills')
    bills = db.relationship('Bill', backref='fixed_bill', lazy='dynamic')  # 生成的账单
    
    # 索引优化
    __table_args__ = (
        db.Index('idx_fixed_bill_user_active', 'user_id', 'is_active'),
        db.Index('idx_fixed_bill_user_type', 'user_id', 'type'),
        db.Index('idx_fixed_bill_next_date', 'user_id', 'start_date'),
    )
    
    def get_next_occurrence(self):
        """获取下一次出现的日期"""
        from datetime import date, timedelta
        
        if not self.is_active:
            return None
        
        if self.end_date and date.today() > self.end_date:
            return None
        
        base_date = self.last_generated_date or self.start_date
        
        if self.cycle == 'daily':
            return base_date + timedelta(days=1)
        elif self.cycle == 'weekly':
            return base_date + timedelta(weeks=1)
        elif self.cycle == 'monthly':
            # 处理月份变化
            if base_date.month == 12:
                next_month = 1
                next_year = base_date.year + 1
            else:
                next_month = base_date.month + 1
                next_year = base_date.year
            
            # 确保日期有效（例如处理31号的问题）
            try:
                return date(next_year, next_month, base_date.day)
            except ValueError:
                # 如果日期不存在（如3月31日），返回月末日期
                if next_month in [4, 6, 9, 11]:
                    return date(next_year, next_month, 30)
                elif next_month == 2:
                    if (next_year % 4 == 0 and next_year % 100 != 0) or (next_year % 400 == 0):
                        return date(next_year, 2, 29)
                    else:
                        return date(next_year, 2, 28)
                else:
                    return date(next_year, next_month, 31)
        elif self.cycle == 'yearly':
            try:
                return date(base_date.year + 1, base_date.month, base_date.day)
            except ValueError:
                # 处理闰年2月29日的问题
                return date(base_date.year + 1, 2, 28)
        
        return None
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'category_id': self.category_id,
            'category_name': self.category.name if self.category else None,
            'name': self.name,
            'amount': self.amount,
            'type': self.type,
            'cycle': self.cycle,
            'day_of_month': self.day_of_month,
            'day_of_week': self.day_of_week,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'is_active': self.is_active,
            'last_generated_date': self.last_generated_date.isoformat() if self.last_generated_date else None,
            'next_occurrence': self.get_next_occurrence().isoformat() if self.get_next_occurrence() else None,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<FixedBill {self.id}: {self.type} {self.amount}>'


class BudgetConfig(db.Model):
    """预算配置模型"""
    __tablename__ = 'budget_configs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True, unique=True)
    warn_status = db.Column(db.Boolean, default=True)  # 是否开启预算超支提醒
    warn_limit = db.Column(db.Float, default=0.8)  # 预算使用率预警阈值（0-1）
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'warn_status': self.warn_status,
            'warn_limit': self.warn_limit,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<BudgetConfig {self.user_id}: warn_status={self.warn_status}>'


class UserSettings(db.Model):
    """用户个性化设置模型"""
    __tablename__ = 'user_settings'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    currency = db.Column(db.String(10), default='CNY')  # 货币单位
    language = db.Column(db.String(10), default='zh-CN')  # 语言
    timezone = db.Column(db.String(50), default='Asia/Shanghai')  # 时区
    date_format = db.Column(db.String(20), default='%Y-%m-%d')  # 日期格式
    notification_enabled = db.Column(db.Boolean, default=True)  # 是否启用通知
    notification_email = db.Column(db.Boolean, default=False)  # 邮件通知
    notification_push = db.Column(db.Boolean, default=True)  # 推送通知
    auto_backup = db.Column(db.Boolean, default=False)  # 自动备份
    backup_frequency = db.Column(db.String(20), default='weekly')  # 备份频率
    privacy_mode = db.Column(db.Boolean, default=False)  # 隐私模式
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'currency': self.currency,
            'language': self.language,
            'timezone': self.timezone,
            'date_format': self.date_format,
            'notification_enabled': self.notification_enabled,
            'notification_email': self.notification_email,
            'notification_push': self.notification_push,
            'auto_backup': self.auto_backup,
            'backup_frequency': self.backup_frequency,
            'privacy_mode': self.privacy_mode,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<UserSettings {self.user_id}>'


class Notification(db.Model):
    """通知消息模型"""
    __tablename__ = 'notifications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    type = db.Column(db.String(50), nullable=False)  # budget_alert, system_msg, etc.
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text)
    is_read = db.Column(db.Boolean, default=False, index=True)
    priority = db.Column(db.String(20), default='normal', index=True)  # low/normal/high/critical
    action_url = db.Column(db.String(255))  # 操作链接
    extra_data = db.Column(db.JSON)  # 附加数据
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    read_at = db.Column(db.DateTime)  # 已读时间
    
    # 索引优化
    __table_args__ = (
        db.Index('idx_notification_user_created', 'user_id', 'created_at'),
        db.Index('idx_notification_user_read', 'user_id', 'is_read'),
        db.Index('idx_notification_priority', 'priority'),
    )
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'type': self.type,
            'title': self.title,
            'content': self.content,
            'is_read': self.is_read,
            'priority': self.priority,
            'action_url': self.action_url,
            'extra_data': self.extra_data,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'read_at': self.read_at.isoformat() if self.read_at else None
        }
    
    def __repr__(self):
        return f'<Notification {self.id}: {self.title}>'


class DataStatistics(db.Model):
    """数据统计模型"""
    __tablename__ = 'data_statistics'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    stat_date = db.Column(db.Date, nullable=False, index=True)  # 统计日期
    stat_type = db.Column(db.String(20), nullable=False, index=True)  # daily/weekly/monthly
    total_income = db.Column(db.Float, default=0)  # 总收入
    total_expense = db.Column(db.Float, default=0)  # 总支出
    net_income = db.Column(db.Float, default=0)  # 净收入
    bill_count = db.Column(db.Integer, default=0)  # 账单数量
    category_breakdown = db.Column(db.JSON)  # 分类明细
    payment_method_breakdown = db.Column(db.JSON)  # 支付方式明细
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # 唯一约束：同一用户同一天同一类型的统计数据唯一
    __table_args__ = (
        db.UniqueConstraint('user_id', 'stat_date', 'stat_type', name='uq_user_stat_date_type'),
        db.Index('idx_stat_user_date_type', 'user_id', 'stat_date', 'stat_type'),
    )
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'stat_date': self.stat_date.isoformat() if self.stat_date else None,
            'stat_type': self.stat_type,
            'total_income': self.total_income,
            'total_expense': self.total_expense,
            'net_income': self.net_income,
            'bill_count': self.bill_count,
            'category_breakdown': self.category_breakdown,
            'payment_method_breakdown': self.payment_method_breakdown,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<DataStatistics {self.user_id}: {self.stat_type} {self.stat_date}>'


class DataBackup(db.Model):
    """数据备份模型"""
    __tablename__ = 'data_backups'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    backup_name = db.Column(db.String(255), nullable=False)  # 备份名称
    backup_type = db.Column(db.String(20), nullable=False)  # manual/auto
    file_path = db.Column(db.String(500))  # 备份文件路径
    file_size = db.Column(db.BigInteger)  # 文件大小（字节）
    record_count = db.Column(db.Integer)  # 记录数量
    backup_date = db.Column(db.DateTime, nullable=False, index=True)  # 备份日期
    is_automatic = db.Column(db.Boolean, default=False, index=True)  # 是否自动备份
    description = db.Column(db.String(500))  # 备份描述
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # 索引优化
    __table_args__ = (
        db.Index('idx_backup_user_date', 'user_id', 'backup_date'),
        db.Index('idx_backup_user_type', 'user_id', 'backup_type'),
    )
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'backup_name': self.backup_name,
            'backup_type': self.backup_type,
            'file_path': self.file_path,
            'file_size': self.file_size,
            'record_count': self.record_count,
            'backup_date': self.backup_date.isoformat() if self.backup_date else None,
            'is_automatic': self.is_automatic,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<DataBackup {self.backup_name}>'


class AuditLog(db.Model):
    """审计日志模型"""
    __tablename__ = 'audit_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    action = db.Column(db.String(50), nullable=False)  # create/update/delete/login/logout
    resource_type = db.Column(db.String(50))  # user/bill/category/etc.
    resource_id = db.Column(db.Integer)  # 资源ID
    ip_address = db.Column(db.String(50))  # IP地址
    user_agent = db.Column(db.String(500))  # 用户代理
    status = db.Column(db.String(20), default='success', index=True)  # success/failed
    error_message = db.Column(db.String(500))  # 错误信息
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # 索引优化
    __table_args__ = (
        db.Index('idx_audit_user_created', 'user_id', 'created_at'),
        db.Index('idx_audit_user_action', 'user_id', 'action'),
        db.Index('idx_audit_status', 'status'),
    )
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'action': self.action,
            'resource_type': self.resource_type,
            'resource_id': self.resource_id,
            'ip_address': self.ip_address,
            'user_agent': self.user_agent,
            'status': self.status,
            'error_message': self.error_message,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<AuditLog {self.user_id}: {self.action}>'