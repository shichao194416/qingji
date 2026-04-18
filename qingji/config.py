"""
轻记 - 智能个人记账应用配置文件
"""
import os
from datetime import timedelta

# 基础配置
class Config:
    """基础配置类"""
    # 密钥配置
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'qingji-secret-key-2024'
    
    # 数据库配置
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(os.path.abspath(os.path.dirname(__file__)), 'instance', 'qingji.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False
    
    # 会话配置
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # 文件上传配置
    UPLOAD_FOLDER = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB最大文件大小
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'}
    
    # OCR配置
    OCR_LANGUAGES = 'chi_sim+eng'
    
    # 腾讯OCR配置
    TENCENT_OCR_SECRET_ID = os.environ.get('TENCENT_OCR_SECRET_ID', 'AKIDsMgw30lOwaEi3GJqOlvsb9CtSqGZu9Sc')
    TENCENT_OCR_SECRET_KEY = os.environ.get('TENCENT_OCR_SECRET_KEY', '1tY1SuAFDD9wW0JF0iDYiw67yncGl9MN')
    TENCENT_OCR_ENABLED = bool(TENCENT_OCR_SECRET_ID and TENCENT_OCR_SECRET_KEY)
    
    # DeepSeek API配置
    DEEPSEEK_API_KEY = os.environ.get('DEEPSEEK_API_KEY', 'sk-1547c0af8c0843dc9be720ad0fa2a3f7')
    
    # AI配置
    AI_ANALYSIS_ENABLED = True
    AI_CHAT_ENABLED = True
    
    # 分页配置
    ITEMS_PER_PAGE = 20
    
    # 默认分类
    DEFAULT_EXPENSE_CATEGORIES = [
        '餐饮', '交通', '购物', '娱乐', '居住', '医疗', '教育', '通讯', '旅行', '其他'
    ]
    
    DEFAULT_INCOME_CATEGORIES = [
        '工资', '奖金', '兼职', '投资', '退款', '红包', '其他'
    ]


class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True
    SQLALCHEMY_ECHO = False


class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False
    SQLALCHEMY_ECHO = False


class TestingConfig(Config):
    """测试环境配置"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False


# 配置字典
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}

# 获取当前配置
def get_config(env='development'):
    """获取指定环境的配置"""
    return config.get(env, config['default'])