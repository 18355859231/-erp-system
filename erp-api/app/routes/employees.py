from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from app.utils.db_utils import DatabaseManager
from app.utils.response import success_response, error_response
from datetime import datetime

bp = Blueprint('employees', __name__, url_prefix='/api/employees')

@bp.route('', methods=['POST'])
@jwt_required()
def create_employee():
    """创建员工信息"""
    conn = None
    try:
        data = request.get_json()
        
        # 获取PostgreSQL连接
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        # 执行插入操作（id列是VARCHAR类型，使用序列生成）
        cursor.execute("""
            INSERT INTO t_employee (id, name, title, gender, birth_date, 
                                   hire_date, region, phone, photo)
            VALUES (nextval('t_employee_id_seq')::varchar, %s, %s, %s, %s, CURRENT_DATE, %s, %s, %s)
            RETURNING id
        """, (
            data.get('name'),
            data.get('title'),
            data.get('gender'),
            data.get('birth_date'),  # 可以为None
            data.get('region'),
            data.get('phone'),
            data.get('photo')
        ))
        
        employee_id = cursor.fetchone()[0]
        conn.commit()
        cursor.close()
        
        # 同时写入MongoDB
        mongo_db = DatabaseManager.get_mongodb_connection()
        employee_doc = {
            '_id': employee_id,
            'name': data.get('name'),
            'title': data.get('title'),
            'gender': data.get('gender'),
            'birthDate': data.get('birth_date'),
            'hireDate': datetime.now().strftime('%Y-%m-%d'),
            'region': data.get('region'),
            'phone': data.get('phone'),
            'photo': data.get('photo'),
            'orders': []
        }
        mongo_db.employee.insert_one(employee_doc)
        
        return success_response({'id': employee_id}, '员工创建成功', 201)
    
    except Exception as e:
        if conn:
            conn.rollback()
        return error_response(f'员工创建失败: {str(e)}', 500)
    finally:
        if conn:
            DatabaseManager.return_postgres_connection(conn)

def get_employee_mongodb(employee_id):
    """从MongoDB获取员工信息"""
    try:
        db = DatabaseManager.get_mongodb_connection()
        
        # 查询员工文档（使用_id字段）
        employee = db.employee.find_one({'_id': employee_id})
        
        if not employee:
            return None
        
        # 转换为统一格式（snake_case）以保持API一致性
        result = {
            'id': employee['_id'],
            'name': employee.get('name'),
            'title': employee.get('title'),
            'gender': employee.get('gender'),
            'birth_date': employee.get('birthDate').isoformat() if employee.get('birthDate') else None,
            'hire_date': employee.get('hireDate').isoformat() if employee.get('hireDate') else None,
            'region': employee.get('region'),
            'phone': employee.get('phone'),
            'photo': employee.get('photo')
        }
        
        return result
    
    except Exception as e:
        raise Exception(f'MongoDB查询失败: {str(e)}')

@bp.route('', methods=['GET'])
def list_employees():
    """获取员工列表"""
    try:
        # 获取查询来源参数（默认从PostgreSQL查询）
        source = request.args.get('source', 'postgres')
        limit = request.args.get('limit', 50, type=int)
        offset = request.args.get('offset', 0, type=int)
        
        if source == 'mongodb':
            # 从MongoDB查询
            mongo_db = DatabaseManager.get_mongodb_connection()
            employees = list(mongo_db.employee.find({}).skip(offset).limit(limit))
            
            # 转换为统一格式
            result = []
            for emp in employees:
                result.append({
                    'id': emp['_id'],
                    'name': emp.get('name'),
                    'title': emp.get('title'),
                    'gender': emp.get('gender'),
                    'birth_date': emp.get('birthDate').isoformat() if emp.get('birthDate') else None,
                    'hire_date': emp.get('hireDate').isoformat() if emp.get('hireDate') else None,
                    'region': emp.get('region'),
                    'phone': emp.get('phone'),
                    'photo': emp.get('photo')
                })
            
            return success_response(result, '获取员工列表成功（MongoDB）')
        else:
            # 从PostgreSQL查询
            conn = DatabaseManager.get_postgres_connection()
            cursor = conn.cursor()
            
            # 查询总数
            cursor.execute("SELECT COUNT(*) FROM t_employee")
            total = cursor.fetchone()[0]
            
            cursor.execute("""
                SELECT id, name, title, gender, birth_date, hire_date, 
                       region, phone, photo
                FROM t_employee
                ORDER BY id
                LIMIT %s OFFSET %s
            """, (limit, offset))
            
            employees = []
            for row in cursor.fetchall():
                employees.append({
                    'id': row[0],
                    'name': row[1],
                    'title': row[2],
                    'gender': row[3],
                    'birth_date': str(row[4]) if row[4] else None,
                    'hire_date': str(row[5]) if row[5] else None,
                    'region': row[6],
                    'phone': row[7],
                    'photo': row[8]
                })
            
            cursor.close()
            return success_response({
                'data': employees,
                'total': total,
                'limit': limit,
                'offset': offset
            }, '获取员工列表成功（PostgreSQL）')
    
    except Exception as e:
        return error_response(f'查询员工列表失败: {str(e)}', 500)

@bp.route('/<employee_id>', methods=['GET'])
def get_employee(employee_id):
    """查询员工信息"""
    try:
        # 获取查询来源参数（默认从PostgreSQL查询）
        source = request.args.get('source', 'postgres')
        
        if source == 'mongodb':
            # 从MongoDB查询
            employee = get_employee_mongodb(employee_id)
            if not employee:
                return error_response('员工不存在', 404)
            return success_response(employee, '获取员工信息成功（MongoDB）')
        else:
            # 从PostgreSQL查询
            conn = DatabaseManager.get_postgres_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT id, name, title, gender, birth_date, hire_date, 
                       region, phone, photo
                FROM t_employee
                WHERE id = %s
            """, (employee_id,))
            
            row = cursor.fetchone()
            cursor.close()
            
            if not row:
                return error_response('员工不存在', 404)
            
            employee = {
                'id': row[0],
                'name': row[1],
                'title': row[2],
                'gender': row[3],
                'birth_date': str(row[4]) if row[4] else None,
                'hire_date': str(row[5]) if row[5] else None,
                'region': row[6],
                'phone': row[7],
                'photo': row[8]
            }
            
            return success_response(employee, '获取员工信息成功（PostgreSQL）')
    
    except Exception as e:
        return error_response(f'查询员工失败: {str(e)}', 500)

from app.utils.validators import Validator
from app.utils.relationship_checker import RelationshipChecker

@bp.route('/<employee_id>', methods=['PUT'])
@jwt_required()
def update_employee(employee_id):
    """更新员工信息"""
    try:
        data = request.get_json()
        
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        # 检查员工是否存在
        cursor.execute("SELECT id FROM t_employee WHERE id = %s", (employee_id,))
        if not cursor.fetchone():
            cursor.close()
            return error_response('员工不存在', 404)
        
        # 构建更新SQL
        update_fields = []
        update_values = []
        
        field_mapping = {
            'name': 'name',
            'title': 'title',
            'gender': 'gender',
            'birth_date': 'birth_date',
            'hire_date': 'hire_date',
            'region': 'region',
            'phone': 'phone',
            'photo': 'photo'
        }
        
        for key, db_field in field_mapping.items():
            if key in data:
                update_fields.append(f"{db_field} = %s")
                update_values.append(data[key])
        
        if not update_fields:
            cursor.close()
            return error_response('没有要更新的字段', 400)
        
        update_values.append(employee_id)
        sql = f"UPDATE t_employee SET {', '.join(update_fields)} WHERE id = %s"
        
        cursor.execute(sql, update_values)
        conn.commit()
        cursor.close()
        
        # MongoDB更新
        try:
            mongo_db = DatabaseManager.get_mongodb_connection()
            mongo_update = {}
            for key in data:
                if key in ['birth_date', 'hire_date']:
                    mongo_key = 'birthDate' if key == 'birth_date' else 'hireDate'
                    mongo_update[mongo_key] = data[key]
                elif key in field_mapping:
                    mongo_update[key] = data[key]
            
            if mongo_update:
                mongo_db.employee.update_one({'_id': employee_id}, {'$set': mongo_update})
        except Exception as mongo_error:
            print(f"MongoDB更新失败: {mongo_error}")
        
        return success_response(None, '员工更新成功')
    
    except Exception as e:
        if conn:
            conn.rollback()
        return error_response(f'员工更新失败: {str(e)}', 500)

@bp.route('/<employee_id>', methods=['DELETE'])
@jwt_required()
def delete_employee(employee_id):
    """删除员工"""
    try:
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        # 检查员工是否存在
        cursor.execute("SELECT id FROM t_employee WHERE id = %s", (employee_id,))
        if not cursor.fetchone():
            cursor.close()
            return error_response('员工不存在', 404)
        
        # 检查依赖关系
        has_deps, msg = RelationshipChecker.check_employee_dependencies(conn, employee_id)
        if has_deps:
            cursor.close()
            return error_response(msg, 409)
        
        # 删除员工
        cursor.execute("DELETE FROM t_employee WHERE id = %s", (employee_id,))
        conn.commit()
        cursor.close()
        
        # MongoDB删除
        try:
            mongo_db = DatabaseManager.get_mongodb_connection()
            mongo_db.employee.delete_one({'_id': employee_id})
        except Exception as mongo_error:
            print(f"MongoDB删除失败: {mongo_error}")
        
        return success_response(None, '员工删除成功')
    
    except Exception as e:
        if conn:
            conn.rollback()
        return error_response(f'员工删除失败: {str(e)}', 500)
