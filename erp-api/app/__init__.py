from flask import Flask, send_from_directory
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from app.config import Config
import os

def create_app():
    """创建Flask应用"""
    # 设置静态文件路径为项目根目录下的static文件夹
    static_folder = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static')
    app = Flask(__name__, static_folder=static_folder, static_url_path='/static')
    app.config.from_object(Config)
    
    # 初始化扩展
    JWTManager(app)
    CORS(app)
    
    # 注册蓝图
    from app.routes import auth, products, orders, employees, customers, shippers, suppliers, categories, authors
    app.register_blueprint(auth.bp)
    app.register_blueprint(products.bp)
    app.register_blueprint(orders.bp)
    app.register_blueprint(employees.bp)
    app.register_blueprint(customers.bp)
    app.register_blueprint(shippers.bp)
    app.register_blueprint(suppliers.bp)
    app.register_blueprint(categories.bp)
    app.register_blueprint(authors.bp)
    
    # 健康检查接口
    @app.route('/health')
    def health():
        return {'status': 'ok', 'message': 'ERP API is running'}
    
    # API信息接口
    @app.route('/api')
    def api_info():
        return {
            'name': 'ERP API',
            'version': '1.0.0',
            'endpoints': {
                'auth': '/api/auth/login',
                'products': '/api/products',
                'orders': '/api/orders',
                'employees': '/api/employees',
                'customers': '/api/customers',
                'shippers': '/api/shippers',
                'suppliers': '/api/suppliers',
                'categories': '/api/categories',
                'authors': '/api/authors'
            }
        }
    
    # 前端页面路由
    @app.route('/')
    def index():
        """首页 - 登录页面"""
        return send_from_directory(app.static_folder, 'index.html')
    
    @app.route('/dashboard')
    def dashboard():
        """仪表板页面"""
        return send_from_directory(os.path.join(app.static_folder, 'pages'), 'dashboard.html')
    
    @app.route('/products')
    def products_page():
        """产品管理页面"""
        return send_from_directory(os.path.join(app.static_folder, 'pages'), 'products.html')
    
    @app.route('/orders')
    def orders_page():
        """订单管理页面"""
        return send_from_directory(os.path.join(app.static_folder, 'pages'), 'orders.html')
    
    @app.route('/categories')
    def categories_page():
        """分类管理页面"""
        return send_from_directory(os.path.join(app.static_folder, 'pages'), 'categories.html')
    
    @app.route('/customers')
    def customers_page():
        """客户管理页面"""
        return send_from_directory(os.path.join(app.static_folder, 'pages'), 'customers.html')
    
    @app.route('/employees')
    def employees_page():
        """员工管理页面"""
        return send_from_directory(os.path.join(app.static_folder, 'pages'), 'employees.html')
    
    @app.route('/suppliers')
    def suppliers_page():
        """供应商管理页面"""
        return send_from_directory(os.path.join(app.static_folder, 'pages'), 'suppliers.html')
    
    @app.route('/shippers')
    def shippers_page():
        """运输商管理页面"""
        return send_from_directory(os.path.join(app.static_folder, 'pages'), 'shippers.html')
    
    @app.route('/authors')
    def authors_page():
        """用户管理页面"""
        return send_from_directory(os.path.join(app.static_folder, 'pages'), 'authors.html')
    
    @app.route('/register')
    def register_page():
        """注册页面"""
        return send_from_directory(app.static_folder, 'register.html')
    
    return app
