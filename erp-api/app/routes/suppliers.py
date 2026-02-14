from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from app.utils.db_utils import DatabaseManager
from app.utils.response import success_response, error_response
from datetime import datetime

bp = Blueprint('suppliers', __name__, url_prefix='/api/suppliers')

@bp.route('', methods=['POST'])
@jwt_required()
def create_supplier():
    """创建供应商信息"""
    conn = None
    try:
        data = request.get_json()
        
        # 获取PostgreSQL连接
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        # 执行插入操作
        cursor.execute("""
            INSERT INTO t_supplier (name, address, province, city, 
                                   region, contact, phone)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING id
        """, (
            data.get('name'),
            data.get('address'),
            data.get('province'),
            data.get('city'),
            data.get('region'),
            data.get('contact'),
            data.get('phone')
        ))
        
        supplier_id = cursor.fetchone()[0]
        conn.commit()
        cursor.close()
        
        # 同时写入MongoDB
        mongo_db = DatabaseManager.get_mongodb_connection()
        supplier_doc = {
            '_id': supplier_id,
            'name': data.get('name'),
            'address': data.get('address'),
            'province': data.get('province'),
            'city': data.get('city'),
            'region': data.get('region'),
            'contact': data.get('contact'),
            'phone': data.get('phone')
        }
        mongo_db.supplier.insert_one(supplier_doc)
        
        return success_response({'id': supplier_id}, '供应商创建成功', 201)
    
    except Exception as e:
        if conn:
            conn.rollback()
        return error_response(f'供应商创建失败: {str(e)}', 500)
    finally:
        if conn:
            DatabaseManager.return_postgres_connection(conn)

def get_supplier_mongodb(supplier_id):
    """从MongoDB获取供应商信息"""
    try:
        db = DatabaseManager.get_mongodb_connection()
        
        # 查询供应商文档（使用_id字段）
        supplier = db.supplier.find_one({'_id': supplier_id})
        
        if not supplier:
            return None
        
        # 转换为统一格式（snake_case）以保持API一致性
        result = {
            'id': supplier['_id'],
            'name': supplier.get('name'),
            'address': supplier.get('address'),
            'province': supplier.get('province'),
            'city': supplier.get('city'),
            'region': supplier.get('region'),
            'contact': supplier.get('contact'),
            'phone': supplier.get('phone')
        }
        
        return result
    
    except Exception as e:
        raise Exception(f'MongoDB查询失败: {str(e)}')

@bp.route('', methods=['GET'])
def list_suppliers():
    """获取供应商列表"""
    conn = None
    try:
        # 获取查询来源参数（默认从PostgreSQL查询）
        source = request.args.get('source', 'postgres')
        limit = request.args.get('limit', 50, type=int)
        offset = request.args.get('offset', 0, type=int)
        
        if source == 'mongodb':
            # 从MongoDB查询
            mongo_db = DatabaseManager.get_mongodb_connection()
            suppliers = list(mongo_db.supplier.find({}).skip(offset).limit(limit))
            
            # 转换为统一格式
            result = []
            for sup in suppliers:
                result.append({
                    'id': sup['_id'],
                    'name': sup.get('name'),
                    'address': sup.get('address'),
                    'province': sup.get('province'),
                    'city': sup.get('city'),
                    'region': sup.get('region'),
                    'contact': sup.get('contact'),
                    'phone': sup.get('phone')
                })
            
            return success_response(result, '获取供应商列表成功（MongoDB）')
        else:
            # 从PostgreSQL查询
            conn = DatabaseManager.get_postgres_connection()
            cursor = conn.cursor()
            
            # 查询总数
            cursor.execute("SELECT COUNT(*) FROM t_supplier")
            total = cursor.fetchone()[0]
            
            cursor.execute("""
                SELECT id, name, address, province, city, region, contact, phone
                FROM t_supplier
                ORDER BY id
                LIMIT %s OFFSET %s
            """, (limit, offset))
            
            suppliers = []
            for row in cursor.fetchall():
                suppliers.append({
                    'id': row[0],
                    'name': row[1],
                    'address': row[2],
                    'province': row[3],
                    'city': row[4],
                    'region': row[5],
                    'contact': row[6],
                    'phone': row[7]
                })
            
            cursor.close()
            return success_response({
                'data': suppliers,
                'total': total,
                'limit': limit,
                'offset': offset
            }, '获取供应商列表成功（PostgreSQL）')
    
    except Exception as e:
        return error_response(f'查询供应商列表失败: {str(e)}', 500)
    finally:
        if conn:
            DatabaseManager.return_postgres_connection(conn)

@bp.route('/<int:supplier_id>', methods=['GET'])
def get_supplier(supplier_id):
    """查询供应商信息"""
    conn = None
    try:
        # 获取查询来源参数（默认从PostgreSQL查询）
        source = request.args.get('source', 'postgres')
        
        if source == 'mongodb':
            # 从MongoDB查询
            supplier = get_supplier_mongodb(supplier_id)
            if not supplier:
                return error_response('供应商不存在', 404)
            return success_response(supplier, '获取供应商信息成功（MongoDB）')
        else:
            # 从PostgreSQL查询
            conn = DatabaseManager.get_postgres_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT id, name, address, province, city, region, contact, phone
                FROM t_supplier
                WHERE id = %s
            """, (supplier_id,))
            
            row = cursor.fetchone()
            cursor.close()
            
            if not row:
                return error_response('供应商不存在', 404)
            
            supplier = {
                'id': row[0],
                'name': row[1],
                'address': row[2],
                'province': row[3],
                'city': row[4],
                'region': row[5],
                'contact': row[6],
                'phone': row[7]
            }
            
            return success_response(supplier, '获取供应商信息成功（PostgreSQL）')
    
    except Exception as e:
        return error_response(f'查询供应商失败: {str(e)}', 500)
    finally:
        if conn:
            DatabaseManager.return_postgres_connection(conn)

from app.utils.validators import Validator
from app.utils.relationship_checker import RelationshipChecker

@bp.route('/<int:supplier_id>', methods=['PUT'])
@jwt_required()
def update_supplier(supplier_id):
    """更新供应商信息"""
    conn = None
    try:
        data = request.get_json()
        
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        # 检查供应商是否存在
        cursor.execute("SELECT id FROM t_supplier WHERE id = %s", (supplier_id,))
        if not cursor.fetchone():
            cursor.close()
            return error_response('供应商不存在', 404)
        
        # 构建更新SQL
        update_fields = []
        update_values = []
        
        field_mapping = {
            'name': 'name',
            'address': 'address',
            'province': 'province',
            'city': 'city',
            'region': 'region',
            'contact': 'contact',
            'phone': 'phone'
        }
        
        for key, db_field in field_mapping.items():
            if key in data:
                update_fields.append(f"{db_field} = %s")
                update_values.append(data[key])
        
        if not update_fields:
            cursor.close()
            return error_response('没有要更新的字段', 400)
        
        update_values.append(supplier_id)
        sql = f"UPDATE t_supplier SET {', '.join(update_fields)} WHERE id = %s"
        
        cursor.execute(sql, update_values)
        conn.commit()
        cursor.close()
        
        # MongoDB更新
        try:
            mongo_db = DatabaseManager.get_mongodb_connection()
            mongo_update = {k: data[k] for k in data if k in field_mapping}
            if mongo_update:
                mongo_db.supplier.update_one({'_id': supplier_id}, {'$set': mongo_update})
        except Exception as mongo_error:
            print(f"MongoDB更新失败: {mongo_error}")
        
        return success_response(None, '供应商更新成功')
    
    except Exception as e:
        if conn:
            conn.rollback()
        return error_response(f'供应商更新失败: {str(e)}', 500)
    finally:
        if conn:
            DatabaseManager.return_postgres_connection(conn)

@bp.route('/<int:supplier_id>', methods=['DELETE'])
@jwt_required()
def delete_supplier(supplier_id):
    """删除供应商"""
    conn = None
    try:
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        # 检查供应商是否存在
        cursor.execute("SELECT id FROM t_supplier WHERE id = %s", (supplier_id,))
        if not cursor.fetchone():
            cursor.close()
            return error_response('供应商不存在', 404)
        
        # 检查依赖关系
        has_deps, msg = RelationshipChecker.check_supplier_dependencies(conn, supplier_id)
        if has_deps:
            cursor.close()
            return error_response(msg, 409)
        
        # 删除供应商
        cursor.execute("DELETE FROM t_supplier WHERE id = %s", (supplier_id,))
        conn.commit()
        cursor.close()
        
        # MongoDB删除
        try:
            mongo_db = DatabaseManager.get_mongodb_connection()
            mongo_db.supplier.delete_one({'_id': supplier_id})
        except Exception as mongo_error:
            print(f"MongoDB删除失败: {mongo_error}")
        
        return success_response(None, '供应商删除成功')
    
    except Exception as e:
        if conn:
            conn.rollback()
        return error_response(f'供应商删除失败: {str(e)}', 500)
    finally:
        if conn:
            DatabaseManager.return_postgres_connection(conn)
