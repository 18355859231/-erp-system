from flask import Blueprint, request
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity
from app.utils.response import success_response, error_response
from app.utils.auth_service import AuthService
from app.utils.db_utils import DatabaseManager
from werkzeug.security import generate_password_hash

bp = Blueprint('auth', __name__, url_prefix='/api/auth')
@bp.route('/register', methods=['POST'])
def register():
    """用户注册接口"""
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        email = data.get('email')
        nickname = data.get('nickname', username)
        
        if not username or not password:
            return error_response('用户名和密码不能为空', 400)
        
        # 检查用户名是否已存在
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT id FROM t_author WHERE username = %s", (username,))
        if cursor.fetchone():
            cursor.close()
            return error_response('用户名已存在', 400)
        
        # 生成密码哈希
        password_hash = generate_password_hash(password)
        
        # 插入新用户
        cursor.execute("""
            INSERT INTO t_author (username, password, email, nickname)
            VALUES (%s, %s, %s, %s)
            RETURNING id
        """, (username, password_hash, email, nickname))
        
        user_id = cursor.fetchone()[0]
        conn.commit()
        cursor.close()
        
        return success_response({
            'id': user_id,
            'username': username,
            'nickname': nickname
        }, '注册成功', 201)
    
    except Exception as e:
        return error_response(f'注册失败: {str(e)}', 500)

@bp.route('/login', methods=['POST'])
def login():
    """用户登录接口"""
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return error_response('用户名和密码不能为空', 400)
        
        # 验证用户
        if AuthService.verify_user(username, password):
            # 生成Token
            access_token = create_access_token(identity=username)
            refresh_token = create_refresh_token(identity=username)
            
            # 存储Token到Redis
            AuthService.store_token(username, access_token)
            
            return success_response({
                'access_token': access_token,
                'refresh_token': refresh_token,
                'token_type': 'Bearer'
            }, '登录成功')
        else:
            return error_response('用户名或密码错误', 401)
    
    except Exception as e:
        return error_response(f'登录失败: {str(e)}', 500)

@bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    """用户登出接口"""
    try:
        # 从请求头获取Token
        auth_header = request.headers.get('Authorization')
        if auth_header:
            token = auth_header.split(' ')[1]
            # 撤销Token
            AuthService.revoke_token(token)
        
        return success_response(None, '登出成功')
    
    except Exception as e:
        return error_response(f'登出失败: {str(e)}', 500)

@bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """刷新Token"""
    try:
        identity = get_jwt_identity()
        access_token = create_access_token(identity=identity)
        return success_response({
            'access_token': access_token
        }, 'Token刷新成功')
    except Exception as e:
        return error_response(f'Token刷新失败: {str(e)}', 500)
