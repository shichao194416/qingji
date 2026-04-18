"""
轻记 - 智能个人记账应用
Flask 主程序
"""
import os
from flask import Flask, send_from_directory
from flask_login import LoginManager, login_required
from flask_cors import CORS

from config import get_config
from models import db, User
from routes import api


def create_app(config_name='development'):
    """应用工厂函数"""
    # 创建应用
    app = Flask(__name__,
                template_folder='templates',
                static_folder='static',
                static_url_path='/static')
    
    # 配置上传文件目录
    uploads_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
    os.makedirs(uploads_dir, exist_ok=True)
    os.makedirs(os.path.join(uploads_dir, 'avatars'), exist_ok=True)
    
    # 加载配置
    app.config.from_object(get_config(config_name))
    
    # 初始化扩展
    db.init_app(app)
    
    # 配置CORS
    CORS(app, 
         supports_credentials=True,
         resources={
             r"/api/*": {
                 "origins": "*",
                 "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
                 "allow_headers": ["Content-Type", "Authorization"]
             }
         })
    
    # 初始化Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'api.login'
    login_manager.login_message = '请先登录'
    login_manager.session_protection = 'strong'
    
    @login_manager.user_loader
    def load_user(user_id):
        """加载用户回调"""
        return User.query.get(int(user_id))
    
    # 注册蓝图
    app.register_blueprint(api, url_prefix='/api')
    
    # 添加根路由 - 直接渲染index.html
    @app.route('/')
    @login_required
    def home():
        from flask import render_template
        return render_template('index.html')
    
    # 页面路由（不带/api前缀）
    @app.route('/main')
    @login_required
    def main_page():
        from flask import render_template
        return render_template('index.html')
    
    @app.route('/analysis')
    @login_required
    def analysis_page():
        from flask import render_template
        return render_template('analysis.html')
    
    @app.route('/budget')
    @login_required
    def budget_page():
        from flask import render_template
        return render_template('budget.html')
    
    @app.route('/register')
    def register_page():
        from flask import render_template
        return render_template('register.html')
    
    # 上传文件访问路由
    @app.route('/uploads/<path:filename>')
    def uploaded_file(filename):
        """访问上传的文件"""
        uploads_dir = os.path.join(app.root_path, 'uploads')
        return send_from_directory(uploads_dir, filename)
    
    # 确保必要的目录存在
    os.makedirs(os.path.join(app.root_path, 'instance'), exist_ok=True)
    os.makedirs(os.path.join(app.root_path, 'uploads'), exist_ok=True)
    
    # 创建数据库表
    with app.app_context():
        db.create_all()
    
    return app


# 启动应用
if __name__ == '__main__':
    app = create_app('development')
    print("\n" + "="*50)
    print("Qingji - Smart Personal Finance App")
    print("="*50)
    print("Access: http://127.0.0.1:5000")
    print("Mobile & Desktop Supported")
    print("="*50 + "\n")
    app.run(host='0.0.0.0', port=5000, debug=True)