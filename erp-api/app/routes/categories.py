from flask import Blueprint, request
from app.utils.db_utils import DatabaseManager
from app.utils.response import success_response, error_response
from app.utils.cache_service import CacheService

bp = Blueprint('categories', __name__, url_prefix='/api/categories')

@bp.route('', methods=['GET'])
def get_categories():
    """查询分类列表"""
    try:
        # 尝试从缓存获取
        cache_key = 'categories_list'
        cached_data = CacheService.get_cache(cache_key)
        if cached_data:
            return success_response(cached_data, '获取分类列表成功（缓存）')
        
        # 从PostgreSQL查询
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, name, parent_id, level
            FROM t_category
            ORDER BY id
        """)
        
        rows = cursor.fetchall()
        cursor.close()
        
        categories = []
        for row in rows:
            categories.append({
                'id': row[0],
                'name': row[1],
                'parent_id': row[2],
                'level': row[3]
            })
        
        # 设置缓存
        CacheService.set_cache(cache_key, categories, 600)
        
        return success_response(categories, '获取分类列表成功')
    
    except Exception as e:
        return error_response(f'查询分类失败: {str(e)}', 500)

@bp.route('/level/<int:level>', methods=['GET'])
def get_categories_by_level(level):
    """按层级查询分类"""
    try:
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, name, parent_id, level
            FROM t_category
            WHERE level = %s
            ORDER BY id
        """, (level,))
        
        rows = cursor.fetchall()
        cursor.close()
        
        categories = []
        for row in rows:
            categories.append({
                'id': row[0],
                'name': row[1],
                'parent_id': row[2],
                'level': row[3]
            })
        
        return success_response(categories, f'获取{level}级分类成功')
    
    except Exception as e:
        return error_response(f'查询分类失败: {str(e)}', 500)

@bp.route('/<category_id>', methods=['GET'])
def get_category(category_id):
    """查询单个分类信息"""
    try:
        # 从PostgreSQL查询
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, name, parent_id, level
            FROM t_category
            WHERE id = %s
        """, (category_id,))
        
        row = cursor.fetchone()
        cursor.close()
        
        if not row:
            return error_response('分类不存在', 404)
        
        category = {
            'id': row[0],
            'name': row[1],
            'parent_id': row[2],
            'level': row[3]
        }
        
        return success_response(category, '获取分类信息成功')
    
    except Exception as e:
        return error_response(f'查询分类失败: {str(e)}', 500)

@bp.route('/mongo', methods=['GET'])
def get_categories_mongo():
    """从MongoDB查询分类（层级结构）"""
    try:
        # 从MongoDB查询
        mongo_db = DatabaseManager.get_mongodb_connection()
        
        # 查询顶级分类
        categories = list(mongo_db.category.find({'level': 1}))
        
        # 转换ObjectId为字符串
        for cat in categories:
            cat['_id'] = str(cat['_id'])
            if 'children' in cat:
                for child in cat['children']:
                    if '_id' in child:
                        child['_id'] = str(child['_id'])
        
        return success_response(categories, '获取分类列表成功（MongoDB）')
    
    except Exception as e:
        return error_response(f'查询分类失败: {str(e)}', 500)

from app.utils.validators import Validator
from app.utils.relationship_checker import RelationshipChecker

@bp.route('', methods=['POST'])
def create_category():
    """创建分类"""
    try:
        data = request.get_json()
        
        # 验证必填字段
        Validator.validate_required_fields(data, ['name'])
        
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        # 检查分类名称是否已存在
        cursor.execute("SELECT id FROM t_category WHERE name = %s", (data['name'],))
        if cursor.fetchone():
            cursor.close()
            return error_response('分类名称已存在', 400)
        
        # 验证父分类
        parent_id = data.get('parent_id')
        if parent_id:
            Validator.validate_foreign_key(conn, 't_category', 'id', parent_id)
            # 获取父分类层级
            cursor.execute("SELECT level FROM t_category WHERE id = %s", (parent_id,))
            parent_level = cursor.fetchone()[0]
            level = parent_level + 1
        else:
            level = 1
        
        # 插入分类
        cursor.execute("""
            INSERT INTO t_category (name, parent_id, level)
            VALUES (%s, %s, %s)
            RETURNING id
        """, (data['name'], parent_id, level))
        
        category_id = cursor.fetchone()[0]
        conn.commit()
        cursor.close()
        
        # MongoDB插入
        try:
            db = DatabaseManager.get_mongodb_connection()
            category_doc = {
                '_id': category_id,
                'name': data['name'],
                'parentId': parent_id,
                'level': level
            }
            db.category.insert_one(category_doc)
        except Exception as mongo_error:
            print(f"MongoDB插入失败: {mongo_error}")
        
        # 清除缓存
        CacheService.delete_cache('categories_list')
        
        return success_response({'id': category_id}, '分类创建成功', 201)
    
    except ValueError as e:
        return error_response(str(e), 400)
    except Exception as e:
        if conn:
            conn.rollback()
        return error_response(f'分类创建失败: {str(e)}', 500)

@bp.route('/<int:category_id>', methods=['PUT'])
def update_category(category_id):
    """更新分类"""
    try:
        data = request.get_json()
        
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        # 检查分类是否存在
        cursor.execute("SELECT id FROM t_category WHERE id = %s", (category_id,))
        if not cursor.fetchone():
            cursor.close()
            return error_response('分类不存在', 404)
        
        # 检查名称唯一性
        if 'name' in data:
            cursor.execute("""
                SELECT id FROM t_category 
                WHERE name = %s AND id != %s
            """, (data['name'], category_id))
            if cursor.fetchone():
                cursor.close()
                return error_response('分类名称已存在', 400)
        
        # 检查循环引用
        if 'parent_id' in data and data['parent_id']:
            if RelationshipChecker.check_circular_reference(conn, category_id, data['parent_id']):
                cursor.close()
                return error_response('不能设置循环引用的父分类', 400)
            
            # 更新层级
            cursor.execute("SELECT level FROM t_category WHERE id = %s", (data['parent_id'],))
            parent_level = cursor.fetchone()[0]
            data['level'] = parent_level + 1
        
        # 构建更新SQL
        update_fields = []
        update_values = []
        
        for key in ['name', 'parent_id', 'level']:
            if key in data:
                update_fields.append(f"{key} = %s")
                update_values.append(data[key])
        
        if not update_fields:
            cursor.close()
            return error_response('没有要更新的字段', 400)
        
        update_values.append(category_id)
        sql = f"UPDATE t_category SET {', '.join(update_fields)} WHERE id = %s"
        
        cursor.execute(sql, update_values)
        conn.commit()
        cursor.close()
        
        # MongoDB更新
        try:
            db = DatabaseManager.get_mongodb_connection()
            mongo_update = {}
            if 'name' in data:
                mongo_update['name'] = data['name']
            if 'parent_id' in data:
                mongo_update['parentId'] = data['parent_id']
            if 'level' in data:
                mongo_update['level'] = data['level']
            
            if mongo_update:
                db.category.update_one({'_id': category_id}, {'$set': mongo_update})
        except Exception as mongo_error:
            print(f"MongoDB更新失败: {mongo_error}")
        
        # 清除缓存
        CacheService.delete_cache('categories_list')
        
        return success_response(None, '分类更新成功')
    
    except ValueError as e:
        return error_response(str(e), 400)
    except Exception as e:
        if conn:
            conn.rollback()
        return error_response(f'分类更新失败: {str(e)}', 500)

@bp.route('/<int:category_id>', methods=['DELETE'])
def delete_category(category_id):
    """删除分类"""
    try:
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        # 检查分类是否存在
        cursor.execute("SELECT id FROM t_category WHERE id = %s", (category_id,))
        if not cursor.fetchone():
            cursor.close()
            return error_response('分类不存在', 404)
        
        # 检查依赖关系
        has_deps, msg = RelationshipChecker.check_category_dependencies(conn, category_id)
        if has_deps:
            cursor.close()
            return error_response(msg, 409)
        
        # 删除分类
        cursor.execute("DELETE FROM t_category WHERE id = %s", (category_id,))
        conn.commit()
        cursor.close()
        
        # MongoDB删除
        try:
            db = DatabaseManager.get_mongodb_connection()
            db.category.delete_one({'_id': category_id})
        except Exception as mongo_error:
            print(f"MongoDB删除失败: {mongo_error}")
        
        # 清除缓存
        CacheService.delete_cache('categories_list')
        
        return success_response(None, '分类删除成功')
    
    except Exception as e:
        if conn:
            conn.rollback()
        return error_response(f'分类删除失败: {str(e)}', 500)
