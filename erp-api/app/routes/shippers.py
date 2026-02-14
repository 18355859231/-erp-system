from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from app.utils.db_utils import DatabaseManager
from app.utils.response import success_response, error_response
from datetime import datetime

bp = Blueprint('shippers', __name__, url_prefix='/api/shippers')

@bp.route('', methods=['POST'])
@jwt_required()
def create_shipper():
    """创建运输商信息"""
    conn = None
    try:
        data = request.get_json()
        
        # 获取PostgreSQL连接
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        # 执行插入操作
        cursor.execute("""
            INSERT INTO t_shipper (name, phone)
            VALUES (%s, %s)
            RETURNING id
        """, (
            data.get('name'),
            data.get('phone')
        ))
        
        shipper_id = cursor.fetchone()[0]
        conn.commit()
        cursor.close()
        
        # 同时写入MongoDB
        mongo_db = DatabaseManager.get_mongodb_connection()
        shipper_doc = {
            '_id': shipper_id,
            'name': data.get('name'),
            'phone': data.get('phone')
        }
        mongo_db.shipper.insert_one(shipper_doc)
        
        return success_response({'id': shipper_id}, '运输商创建成功', 201)
    
    except Exception as e:
        if conn:
            conn.rollback()
        return error_response(f'运输商创建失败: {str(e)}', 500)
    finally:
        if conn:
            DatabaseManager.return_postgres_connection(conn)

def get_shipper_mongodb(shipper_id):
    """从MongoDB获取运输商信息"""
    try:
        db = DatabaseManager.get_mongodb_connection()
        
        # 查询运输商文档（使用_id字段）
        shipper = db.shipper.find_one({'_id': shipper_id})
        
        if not shipper:
            return None
        
        # 转换为统一格式（snake_case）以保持API一致性
        result = {
            'id': shipper['_id'],
            'name': shipper.get('name'),
            'phone': shipper.get('phone')
        }
        
        return result
    
    except Exception as e:
        raise Exception(f'MongoDB查询失败: {str(e)}')

@bp.route('', methods=['GET'])
def list_shippers():
    """获取运输商列表"""
    conn = None
    try:
        # 获取查询来源参数（默认从PostgreSQL查询）
        source = request.args.get('source', 'postgres')
        limit = request.args.get('limit', 50, type=int)
        offset = request.args.get('offset', 0, type=int)
        
        if source == 'mongodb':
            # 从MongoDB查询
            mongo_db = DatabaseManager.get_mongodb_connection()
            shippers = list(mongo_db.shipper.find({}).skip(offset).limit(limit))
            
            # 转换为统一格式
            result = []
            for ship in shippers:
                result.append({
                    'id': ship['_id'],
                    'name': ship.get('name'),
                    'phone': ship.get('phone')
                })
            
            return success_response(result, '获取运输商列表成功（MongoDB）')
        else:
            # 从PostgreSQL查询
            conn = DatabaseManager.get_postgres_connection()
            cursor = conn.cursor()
            
            # 查询总数
            cursor.execute("SELECT COUNT(*) FROM t_shipper")
            total = cursor.fetchone()[0]
            
            cursor.execute("""
                SELECT id, name, phone
                FROM t_shipper
                ORDER BY id
                LIMIT %s OFFSET %s
            """, (limit, offset))
            
            shippers = []
            for row in cursor.fetchall():
                shippers.append({
                    'id': row[0],
                    'name': row[1],
                    'phone': row[2]
                })
            
            cursor.close()
            return success_response({
                'data': shippers,
                'total': total,
                'limit': limit,
                'offset': offset
            }, '获取运输商列表成功（PostgreSQL）')
    
    except Exception as e:
        return error_response(f'查询运输商列表失败: {str(e)}', 500)
    finally:
        if conn:
            DatabaseManager.return_postgres_connection(conn)

@bp.route('/<int:shipper_id>', methods=['GET'])
def get_shipper(shipper_id):
    """查询运输商信息"""
    conn = None
    try:
        # 获取查询来源参数（默认从PostgreSQL查询）
        source = request.args.get('source', 'postgres')
        
        if source == 'mongodb':
            # 从MongoDB查询
            shipper = get_shipper_mongodb(shipper_id)
            if not shipper:
                return error_response('运输商不存在', 404)
            return success_response(shipper, '获取运输商信息成功（MongoDB）')
        else:
            # 从PostgreSQL查询
            conn = DatabaseManager.get_postgres_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT id, name, phone
                FROM t_shipper
                WHERE id = %s
            """, (shipper_id,))
            
            row = cursor.fetchone()
            cursor.close()
            
            if not row:
                return error_response('运输商不存在', 404)
            
            shipper = {
                'id': row[0],
                'name': row[1],
                'phone': row[2]
            }
            
            return success_response(shipper, '获取运输商信息成功（PostgreSQL）')
    
    except Exception as e:
        return error_response(f'查询运输商失败: {str(e)}', 500)
    finally:
        if conn:
            DatabaseManager.return_postgres_connection(conn)

from app.utils.validators import Validator
from app.utils.relationship_checker import RelationshipChecker

@bp.route('/<int:shipper_id>', methods=['PUT'])
@jwt_required()
def update_shipper(shipper_id):
    """更新运输商信息"""
    conn = None
    try:
        data = request.get_json()
        
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        # 检查运输商是否存在
        cursor.execute("SELECT id FROM t_shipper WHERE id = %s", (shipper_id,))
        if not cursor.fetchone():
            cursor.close()
            return error_response('运输商不存在', 404)
        
        # 构建更新SQL
        update_fields = []
        update_values = []
        
        if 'name' in data:
            update_fields.append("name = %s")
            update_values.append(data['name'])
        
        if 'phone' in data:
            update_fields.append("phone = %s")
            update_values.append(data['phone'])
        
        if not update_fields:
            cursor.close()
            return error_response('没有要更新的字段', 400)
        
        update_values.append(shipper_id)
        sql = f"UPDATE t_shipper SET {', '.join(update_fields)} WHERE id = %s"
        
        cursor.execute(sql, update_values)
        conn.commit()
        cursor.close()
        
        # MongoDB更新
        try:
            mongo_db = DatabaseManager.get_mongodb_connection()
            mongo_update = {}
            if 'name' in data:
                mongo_update['name'] = data['name']
            if 'phone' in data:
                mongo_update['phone'] = data['phone']
            
            if mongo_update:
                mongo_db.shipper.update_one({'_id': shipper_id}, {'$set': mongo_update})
        except Exception as mongo_error:
            print(f"MongoDB更新失败: {mongo_error}")
        
        return success_response(None, '运输商更新成功')
    
    except Exception as e:
        if conn:
            conn.rollback()
        return error_response(f'运输商更新失败: {str(e)}', 500)
    finally:
        if conn:
            DatabaseManager.return_postgres_connection(conn)

@bp.route('/<int:shipper_id>', methods=['DELETE'])
@jwt_required()
def delete_shipper(shipper_id):
    """删除运输商"""
    conn = None
    try:
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        # 检查运输商是否存在
        cursor.execute("SELECT id FROM t_shipper WHERE id = %s", (shipper_id,))
        if not cursor.fetchone():
            cursor.close()
            return error_response('运输商不存在', 404)
        
        # 检查依赖关系
        has_deps, msg = RelationshipChecker.check_shipper_dependencies(conn, shipper_id)
        if has_deps:
            cursor.close()
            return error_response(msg, 409)
        
        # 删除运输商
        cursor.execute("DELETE FROM t_shipper WHERE id = %s", (shipper_id,))
        conn.commit()
        cursor.close()
        
        # MongoDB删除
        try:
            mongo_db = DatabaseManager.get_mongodb_connection()
            mongo_db.shipper.delete_one({'_id': shipper_id})
        except Exception as mongo_error:
            print(f"MongoDB删除失败: {mongo_error}")
        
        return success_response(None, '运输商删除成功')
    
    except Exception as e:
        if conn:
            conn.rollback()
        return error_response(f'运输商删除失败: {str(e)}', 500)
    finally:
        if conn:
            DatabaseManager.return_postgres_connection(conn)
