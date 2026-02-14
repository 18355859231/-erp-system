from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from app.utils.db_utils import DatabaseManager
from app.utils.response import success_response, error_response
from werkzeug.security import generate_password_hash

bp = Blueprint('authors', __name__, url_prefix='/api/authors')

@bp.route('', methods=['GET'])
def get_authors():
    """查询用户列表（支持PostgreSQL和MongoDB）"""
    conn = None
    try:
        # 获取数据源参数
        source = request.args.get('source', 'postgres')
        limit = request.args.get('limit', 50, type=int)
        
        if source == 'mongodb':
            # 从MongoDB查询
            mongo_db = DatabaseManager.get_mongodb_connection()
            authors = list(mongo_db.author.find({}, {'password': 0}).limit(limit))
            
            # 转换_id为id
            for author in authors:
                if '_id' in author:
                    author['id'] = author['_id']
                    del author['_id']
        else:
            # 从PostgreSQL查询
            conn = DatabaseManager.get_postgres_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT id, username, email, nickname
                FROM t_author
                ORDER BY id
                LIMIT %s
            """, (limit,))
            
            authors = []
            for row in cursor.fetchall():
                authors.append({
                    'id': row[0],
                    'username': row[1],
                    'email': row[2],
                    'nickname': row[3]
                })
            
            cursor.close()
        
        return success_response(authors, '获取用户列表成功')
    
    except Exception as e:
        return error_response(f'查询用户失败: {str(e)}', 500)
    finally:
        if conn:
            DatabaseManager.return_postgres_connection(conn)

@bp.route('/<int:author_id>', methods=['GET'])
def get_author(author_id):
    """查询单个用户信息（支持PostgreSQL和MongoDB）"""
    conn = None
    try:
        # 获取数据源参数
        source = request.args.get('source', 'postgres')
        
        if source == 'mongodb':
            # 从MongoDB查询
            mongo_db = DatabaseManager.get_mongodb_connection()
            author = mongo_db.author.find_one({'_id': author_id}, {'password': 0})
            
            if not author:
                return error_response('用户不存在', 404)
            
            # 转换_id为id
            author['id'] = author['_id']
            del author['_id']
        else:
            # 从PostgreSQL查询
            conn = DatabaseManager.get_postgres_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT id, username, email, nickname
                FROM t_author
                WHERE id = %s
            """, (author_id,))
            
            row = cursor.fetchone()
            cursor.close()
            
            if not row:
                return error_response('用户不存在', 404)
            
            author = {
                'id': row[0],
                'username': row[1],
                'email': row[2],
                'nickname': row[3]
            }
        
        return success_response(author, '获取用户信息成功')
    
    except Exception as e:
        return error_response(f'查询用户失败: {str(e)}', 500)
    finally:
        if conn:
            DatabaseManager.return_postgres_connection(conn)

@bp.route('/<int:author_id>', methods=['DELETE'])
@jwt_required()
def delete_author(author_id):
    """删除用户（仅管理员，不能删除admin用户）"""
    conn = None
    try:
        from flask_jwt_extended import get_jwt_identity
        current_user = get_jwt_identity()
        
        # 只有admin可以删除用户
        if current_user != 'admin':
            return error_response('权限不足，只有管理员可以删除用户', 403)
        
        # 从PostgreSQL查询用户
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT username FROM t_author WHERE id = %s", (author_id,))
        row = cursor.fetchone()
        
        if not row:
            cursor.close()
            return error_response('用户不存在', 404)
        
        username = row[0]
        
        # 不能删除admin用户
        if username == 'admin':
            cursor.close()
            return error_response('不能删除管理员账户', 403)
        
        # 删除用户
        cursor.execute("DELETE FROM t_author WHERE id = %s", (author_id,))
        conn.commit()
        cursor.close()
        
        # 同时从MongoDB删除
        try:
            mongo_db = DatabaseManager.get_mongodb_connection()
            mongo_db.author.delete_one({'_id': author_id})
        except Exception as mongo_error:
            print(f"MongoDB删除失败: {mongo_error}")
        
        return success_response(None, '删除用户成功')
    
    except Exception as e:
        if conn:
            conn.rollback()
        return error_response(f'删除用户失败: {str(e)}', 500)
    finally:
        if conn:
            DatabaseManager.return_postgres_connection(conn)

@bp.route('', methods=['POST'])
def create_author():
    """用户注册接口（双写PostgreSQL和MongoDB）"""
    conn = None
    try:
        data = request.get_json()
        
        # 验证必填字段
        required_fields = ['username', 'password', 'email', 'nickname']
        for field in required_fields:
            if not data.get(field):
                return error_response(f'缺少必填字段: {field}', 400)
        
        # 加密密码
        hashed_password = generate_password_hash(data.get('password'))
        
        # PostgreSQL实现
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        # 检查用户名是否已存在
        cursor.execute("SELECT id FROM t_author WHERE username = %s", (data.get('username'),))
        if cursor.fetchone():
            cursor.close()
            return error_response('用户名已存在', 400)
        
        # 检查邮箱是否已存在
        cursor.execute("SELECT id FROM t_author WHERE email = %s", (data.get('email'),))
        if cursor.fetchone():
            cursor.close()
            return error_response('邮箱已被注册', 400)
        
        # 插入用户数据
        cursor.execute("""
            INSERT INTO t_author (username, password, email, nickname)
            VALUES (%s, %s, %s, %s)
            RETURNING id
        """, (
            data.get('username'),
            hashed_password,
            data.get('email'),
            data.get('nickname')
        ))
        
        author_id = cursor.fetchone()[0]
        conn.commit()
        cursor.close()
        
        # 同时写入MongoDB
        try:
            mongo_db = DatabaseManager.get_mongodb_connection()
            author_doc = {
                '_id': author_id,
                'username': data.get('username'),
                'password': hashed_password,
                'email': data.get('email'),
                'nickname': data.get('nickname')
            }
            mongo_db.author.insert_one(author_doc)
        except Exception as mongo_error:
            print(f"MongoDB写入失败: {mongo_error}")
        
        return success_response({'id': author_id}, '用户注册成功', 201)
    
    except Exception as e:
        if conn:
            conn.rollback()
        return error_response(f'用户注册失败: {str(e)}', 500)
    finally:
        if conn:
            DatabaseManager.return_postgres_connection(conn)
