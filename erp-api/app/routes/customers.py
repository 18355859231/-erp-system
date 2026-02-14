from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from app.utils.db_utils import DatabaseManager
from app.utils.response import success_response, error_response
from datetime import datetime

bp = Blueprint('customers', __name__, url_prefix='/api/customers')

@bp.route('', methods=['POST'])
@jwt_required()
def create_customer():
    """创建客户信息"""
    conn = None
    try:
        data = request.get_json()
        
        # 获取PostgreSQL连接
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        # 执行插入操作
        cursor.execute("""
            INSERT INTO t_customer (name, contact, province, city, 
                                   address, region, phone)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING id
        """, (
            data.get('name'),
            data.get('contact'),
            data.get('province'),
            data.get('city'),
            data.get('address'),
            data.get('region'),
            data.get('phone')
        ))
        
        customer_id = cursor.fetchone()[0]
        conn.commit()
        cursor.close()
        
        # 同时写入MongoDB
        mongo_db = DatabaseManager.get_mongodb_connection()
        customer_doc = {
            '_id': customer_id,
            'name': data.get('name'),
            'contact': data.get('contact'),
            'province': data.get('province'),
            'city': data.get('city'),
            'address': data.get('address'),
            'region': data.get('region'),
            'phone': data.get('phone'),
            'orders': []
        }
        mongo_db.customer.insert_one(customer_doc)
        
        return success_response({'id': customer_id}, '客户创建成功', 201)
    
    except Exception as e:
        if conn:
            conn.rollback()
        return error_response(f'客户创建失败: {str(e)}', 500)
    finally:
        if conn:
            DatabaseManager.return_postgres_connection(conn)

def get_customer_mongodb(customer_id):
    """从MongoDB获取客户信息"""
    try:
        db = DatabaseManager.get_mongodb_connection()
        
        # 查询客户文档（使用_id字段）
        customer = db.customer.find_one({'_id': customer_id})
        
        if not customer:
            return None
        
        # 转换为统一格式（snake_case）以保持API一致性
        result = {
            'id': customer['_id'],
            'name': customer.get('name'),
            'contact': customer.get('contact'),
            'province': customer.get('province'),
            'city': customer.get('city'),
            'address': customer.get('address'),
            'region': customer.get('region'),
            'phone': customer.get('phone')
        }
        
        return result
    
    except Exception as e:
        raise Exception(f'MongoDB查询失败: {str(e)}')

@bp.route('/<int:customer_id>', methods=['GET'])
def get_customer(customer_id):
    """查询客户信息"""
    conn = None
    try:
        # 获取查询来源参数（默认从PostgreSQL查询）
        source = request.args.get('source', 'postgres')
        
        if source == 'mongodb':
            # 从MongoDB查询
            customer = get_customer_mongodb(customer_id)
            if not customer:
                return error_response('客户不存在', 404)
            return success_response(customer, '获取客户信息成功（MongoDB）')
        else:
            # 从PostgreSQL查询
            conn = DatabaseManager.get_postgres_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT id, name, contact, province, city, address, region, phone
                FROM t_customer
                WHERE id = %s
            """, (customer_id,))
            
            row = cursor.fetchone()
            cursor.close()
            
            if not row:
                return error_response('客户不存在', 404)
            
            customer = {
                'id': row[0],
                'name': row[1],
                'contact': row[2],
                'province': row[3],
                'city': row[4],
                'address': row[5],
                'region': row[6],
                'phone': row[7]
            }
            
            return success_response(customer, '获取客户信息成功（PostgreSQL）')
    
    except Exception as e:
        return error_response(f'查询客户失败: {str(e)}', 500)
    finally:
        if conn:
            DatabaseManager.return_postgres_connection(conn)

@bp.route('', methods=['GET'])
def list_customers():
    """获取客户列表"""
    conn = None
    try:
        limit = request.args.get('limit', 50, type=int)
        offset = request.args.get('offset', 0, type=int)
        
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        # 查询总数
        cursor.execute("SELECT COUNT(*) FROM t_customer")
        total = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT id, name, contact, phone, address, province, city, region
            FROM t_customer
            ORDER BY id DESC
            LIMIT %s OFFSET %s
        """, (limit, offset))
        
        customers = []
        for row in cursor.fetchall():
            customers.append({
                'id': row[0],
                'name': row[1],
                'contact': row[2],
                'phone': row[3],
                'address': row[4],
                'province': row[5],
                'city': row[6],
                'region': row[7]
            })
        
        cursor.close()
        
        return success_response({
            'data': customers,
            'total': total,
            'limit': limit,
            'offset': offset
        }, '获取客户列表成功')
    
    except Exception as e:
        return error_response(f'获取客户列表失败: {str(e)}', 500)
    finally:
        if conn:
            DatabaseManager.return_postgres_connection(conn)

from app.utils.validators import Validator
from app.utils.relationship_checker import RelationshipChecker

@bp.route('/<int:customer_id>', methods=['PUT'])
@jwt_required()
def update_customer(customer_id):
    """更新客户信息"""
    conn = None
    try:
        data = request.get_json()
        
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        # 检查客户是否存在
        cursor.execute("SELECT id FROM t_customer WHERE id = %s", (customer_id,))
        if not cursor.fetchone():
            cursor.close()
            return error_response('客户不存在', 404)
        
        # 构建更新SQL
        update_fields = []
        update_values = []
        
        field_mapping = {
            'name': 'name',
            'contact': 'contact',
            'province': 'province',
            'city': 'city',
            'address': 'address',
            'region': 'region',
            'phone': 'phone'
        }
        
        for key, db_field in field_mapping.items():
            if key in data:
                update_fields.append(f"{db_field} = %s")
                update_values.append(data[key])
        
        if not update_fields:
            cursor.close()
            return error_response('没有要更新的字段', 400)
        
        update_values.append(customer_id)
        sql = f"UPDATE t_customer SET {', '.join(update_fields)} WHERE id = %s"
        
        cursor.execute(sql, update_values)
        conn.commit()
        cursor.close()
        
        # MongoDB更新
        try:
            mongo_db = DatabaseManager.get_mongodb_connection()
            mongo_update = {k: data[k] for k in data if k in field_mapping}
            if mongo_update:
                mongo_db.customer.update_one({'_id': customer_id}, {'$set': mongo_update})
        except Exception as mongo_error:
            print(f"MongoDB更新失败: {mongo_error}")
        
        return success_response(None, '客户更新成功')
    
    except Exception as e:
        if conn:
            conn.rollback()
        return error_response(f'客户更新失败: {str(e)}', 500)
    finally:
        if conn:
            DatabaseManager.return_postgres_connection(conn)

@bp.route('/<int:customer_id>', methods=['DELETE'])
@jwt_required()
def delete_customer(customer_id):
    """删除客户"""
    conn = None
    try:
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        # 检查客户是否存在
        cursor.execute("SELECT id FROM t_customer WHERE id = %s", (customer_id,))
        if not cursor.fetchone():
            cursor.close()
            return error_response('客户不存在', 404)
        
        # 检查依赖关系
        has_deps, msg = RelationshipChecker.check_customer_dependencies(conn, customer_id)
        if has_deps:
            cursor.close()
            return error_response(msg, 409)
        
        # 删除客户
        cursor.execute("DELETE FROM t_customer WHERE id = %s", (customer_id,))
        conn.commit()
        cursor.close()
        
        # MongoDB删除
        try:
            mongo_db = DatabaseManager.get_mongodb_connection()
            mongo_db.customer.delete_one({'_id': customer_id})
        except Exception as mongo_error:
            print(f"MongoDB删除失败: {mongo_error}")
        
        return success_response(None, '客户删除成功')
    
    except Exception as e:
        if conn:
            conn.rollback()
        return error_response(f'客户删除失败: {str(e)}', 500)
    finally:
        if conn:
            DatabaseManager.return_postgres_connection(conn)

@bp.route('/search', methods=['GET'])
def search_customers():
    """搜索客户"""
    conn = None
    try:
        keyword = request.args.get('keyword', '').strip()
        phone = request.args.get('phone', '').strip()
        province = request.args.get('province', '').strip()
        city = request.args.get('city', '').strip()
        limit = request.args.get('limit', 50, type=int)
        offset = request.args.get('offset', 0, type=int)
        
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        # 构建查询条件
        conditions = []
        params = []
        
        if keyword:
            conditions.append("(name LIKE %s OR contact LIKE %s)")
            params.extend([f'%{keyword}%', f'%{keyword}%'])
        
        if phone:
            conditions.append("phone LIKE %s")
            params.append(f'%{phone}%')
        
        if province:
            conditions.append("province = %s")
            params.append(province)
        
        if city:
            conditions.append("city = %s")
            params.append(city)
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        
        # 查询总数
        cursor.execute(f"SELECT COUNT(*) FROM t_customer WHERE {where_clause}", params)
        total = cursor.fetchone()[0]
        
        # 查询数据
        params.extend([limit, offset])
        cursor.execute(f"""
            SELECT id, name, contact, phone, address, province, city, region
            FROM t_customer
            WHERE {where_clause}
            ORDER BY id DESC
            LIMIT %s OFFSET %s
        """, params)
        
        customers = []
        for row in cursor.fetchall():
            customers.append({
                'id': row[0],
                'name': row[1],
                'contact': row[2],
                'phone': row[3],
                'address': row[4],
                'province': row[5],
                'city': row[6],
                'region': row[7]
            })
        
        cursor.close()
        
        return success_response({
            'data': customers,
            'total': total,
            'limit': limit,
            'offset': offset
        }, '搜索客户成功')
    
    except Exception as e:
        return error_response(f'搜索客户失败: {str(e)}', 500)
    finally:
        if conn:
            DatabaseManager.return_postgres_connection(conn)
