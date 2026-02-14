from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from datetime import datetime
from app.utils.db_utils import DatabaseManager
from app.utils.response import success_response, error_response
from app.utils.cache_service import CacheService
from app.utils.validators import Validator
from app.utils.relationship_checker import RelationshipChecker

bp = Blueprint('products', __name__, url_prefix='/api/products')

@bp.route('', methods=['POST'])
@jwt_required()
def create_product():
    """创建产品信息"""
    conn = None
    try:
        data = request.get_json()
        # PostgreSQL实现
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        # 获取当前最大的产品ID并+1
        cursor.execute("SELECT COALESCE(MAX(id), 0) + 1 FROM t_product")
        product_id = cursor.fetchone()[0]
        
        cursor.execute("""
            INSERT INTO t_product (id, brand, name, category_id, bar_code, 
                                  quantity_per_unit, unit_price, units_in_stock, 
                                  units_sell, units_total)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            product_id,
            data.get('brand'),
            data.get('name'),
            data.get('category_id'),
            data.get('bar_code'),
            data.get('quantity_per_unit'),
            data.get('unit_price'),
            data.get('units_in_stock', 0),
            data.get('units_sell', 0),
            data.get('units_total', 0)
        ))
        
        conn.commit()
        cursor.close()
        
        # MongoDB实现
        db = DatabaseManager.get_mongodb_connection()
        product_doc = {
            'id': product_id,
            'brand': data.get('brand'),
            'name': data.get('name'),
            'category_id': data.get('category_id'),
            'bar_code': data.get('bar_code'),
            'quantity_per_unit': data.get('quantity_per_unit'),
            'unit_price': float(data.get('unit_price', 0)),
            'units_in_stock': int(data.get('units_in_stock', 0)),
            'units_sell': int(data.get('units_sell', 0)),
            'units_total': int(data.get('units_total', 0)),
            'created_at': datetime.now()
        }
        db.product.insert_one(product_doc)
        
        # 清除缓存
        CacheService.delete_cache('products_list')
        
        return success_response({'id': product_id}, '产品创建成功', 201)
    
    except Exception as e:
        if conn:
            conn.rollback()
        return error_response(f'产品创建失败: {str(e)}', 500)
    finally:
        if conn:
            DatabaseManager.return_postgres_connection(conn)

def get_product_mongodb(product_id):
    """从MongoDB获取产品信息"""
    try:
        db = DatabaseManager.get_mongodb_connection()
        # 查询产品文档
        product = db.product.find_one({'id': product_id})
        if not product:
            return None
        # 转换ObjectId为字符串
        product['_id'] = str(product['_id'])
        # 转换datetime为ISO格式字符串
        if 'created_at' in product:
            product['created_at'] = product['created_at'].isoformat()
        return product
    except Exception as e:
        raise Exception(f'MongoDB查询失败: {str(e)}')

@bp.route('/<int:product_id>', methods=['GET'])
def get_product(product_id):
    """获取产品详情（优化版：只查PostgreSQL）"""
    conn = None
    try:
        # 尝试从缓存获取
        cache_key = f'product_{product_id}'
        cached_data = CacheService.get_cache(cache_key)
        if cached_data:
            return success_response(cached_data, '获取产品信息成功（缓存）')
        
        # 从PostgreSQL数据库查询（性能优化：不再查询MongoDB）
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, brand, name, category_id, bar_code, quantity_per_unit,
                   unit_price, units_in_stock, units_sell, units_total
            FROM t_product WHERE id = %s
        """, (product_id,))
        
        row = cursor.fetchone()
        cursor.close()
        
        if not row:
            return error_response('产品不存在', 404)
        
        # 构建产品对象
        product = {
            'id': row[0],
            'brand': row[1],
            'name': row[2],
            'category_id': row[3],
            'bar_code': row[4],
            'quantity_per_unit': row[5],
            'unit_price': float(row[6]) if row[6] else None,
            'units_in_stock': row[7],
            'units_sell': row[8],
            'units_total': row[9]
        }
        
        # 存入缓存（10分钟过期，增加缓存时间）
        CacheService.set_cache(cache_key, product, 600)
        
        return success_response(product, '获取产品信息成功')
    
    except Exception as e:
        return error_response(f'获取产品信息失败: {str(e)}', 500)
    finally:
        if conn:
            DatabaseManager.return_postgres_connection(conn)

@bp.route('', methods=['GET'])
def list_products():
    """获取产品列表"""
    conn = None
    try:
        limit = request.args.get('limit', 50, type=int)
        offset = request.args.get('offset', 0, type=int)
        
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        # 查询总数
        cursor.execute("SELECT COUNT(*) FROM t_product")
        total = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT id, brand, name, category_id, unit_price, units_in_stock
            FROM t_product
            ORDER BY id DESC
            LIMIT %s OFFSET %s
        """, (limit, offset))
        
        products = []
        for row in cursor.fetchall():
            products.append({
                'id': row[0],
                'brand': row[1],
                'name': row[2],
                'category_id': row[3],
                'unit_price': float(row[4]) if row[4] else None,
                'units_in_stock': row[5]
            })
        
        cursor.close()
        
        return success_response({
            'data': products,
            'total': total,
            'limit': limit,
            'offset': offset
        }, '获取产品列表成功')
    
    except Exception as e:
        return error_response(f'获取产品列表失败: {str(e)}', 500)
    finally:
        if conn:
            DatabaseManager.return_postgres_connection(conn)

@bp.route('/<int:product_id>', methods=['PUT'])
@jwt_required()
def update_product(product_id):
    """更新产品信息"""
    conn = None
    try:
        data = request.get_json()
        
        # 验证数据
        if 'unit_price' in data:
            Validator.validate_positive_number(data['unit_price'], '单价')
        if 'units_in_stock' in data:
            Validator.validate_non_negative_number(data['units_in_stock'], '库存数量')
        if 'units_sell' in data:
            Validator.validate_non_negative_number(data['units_sell'], '已售数量')
        if 'units_total' in data:
            Validator.validate_non_negative_number(data['units_total'], '总数量')
        
        # PostgreSQL更新
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        # 检查产品是否存在
        cursor.execute("SELECT id FROM t_product WHERE id = %s", (product_id,))
        if not cursor.fetchone():
            cursor.close()
            return error_response('产品不存在', 404)
        
        # 验证外键
        if 'category_id' in data and data['category_id']:
            Validator.validate_foreign_key(conn, 't_category', 'id', data['category_id'])
        
        # 构建更新SQL
        update_fields = []
        update_values = []
        
        field_mapping = {
            'brand': 'brand',
            'name': 'name',
            'category_id': 'category_id',
            'bar_code': 'bar_code',
            'quantity_per_unit': 'quantity_per_unit',
            'unit_price': 'unit_price',
            'units_in_stock': 'units_in_stock',
            'units_sell': 'units_sell',
            'units_total': 'units_total'
        }
        
        for key, db_field in field_mapping.items():
            if key in data:
                update_fields.append(f"{db_field} = %s")
                update_values.append(data[key])
        
        if not update_fields:
            cursor.close()
            return error_response('没有要更新的字段', 400)
        
        update_values.append(product_id)
        sql = f"UPDATE t_product SET {', '.join(update_fields)} WHERE id = %s"
        
        cursor.execute(sql, update_values)
        conn.commit()
        cursor.close()
        
        # MongoDB更新
        try:
            db = DatabaseManager.get_mongodb_connection()
            mongo_update = {}
            for key in data:
                if key in ['unit_price', 'units_in_stock', 'units_sell', 'units_total']:
                    mongo_update[key] = float(data[key]) if data[key] is not None else 0
                else:
                    mongo_update[key] = data[key]
            
            if mongo_update:
                mongo_update['updated_at'] = datetime.now()
                db.product.update_one({'id': product_id}, {'$set': mongo_update})
        except Exception as mongo_error:
            print(f"MongoDB更新失败: {mongo_error}")
        
        # 清除缓存
        CacheService.delete_cache(f'product_{product_id}_postgres')
        CacheService.delete_cache(f'product_{product_id}_mongodb')
        CacheService.delete_cache('products_list')
        
        return success_response(None, '产品更新成功')
    
    except ValueError as e:
        return error_response(str(e), 400)
    except Exception as e:
        if conn:
            conn.rollback()
        return error_response(f'产品更新失败: {str(e)}', 500)
    finally:
        if conn:
            DatabaseManager.return_postgres_connection(conn)

@bp.route('/<int:product_id>', methods=['DELETE'])
@jwt_required()
def delete_product(product_id):
    """删除产品"""
    conn = None
    try:
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        # 检查产品是否存在
        cursor.execute("SELECT id FROM t_product WHERE id = %s", (product_id,))
        if not cursor.fetchone():
            cursor.close()
            return error_response('产品不存在', 404)
        
        # 检查是否有订单关联
        has_deps, msg = RelationshipChecker.check_product_dependencies(conn, product_id)
        if has_deps:
            cursor.close()
            return error_response(msg, 409)
        
        # 删除产品
        cursor.execute("DELETE FROM t_product WHERE id = %s", (product_id,))
        conn.commit()
        cursor.close()
        
        # MongoDB删除
        try:
            db = DatabaseManager.get_mongodb_connection()
            db.product.delete_one({'id': product_id})
        except Exception as mongo_error:
            print(f"MongoDB删除失败: {mongo_error}")
        
        # 清除缓存
        CacheService.delete_cache(f'product_{product_id}_postgres')
        CacheService.delete_cache(f'product_{product_id}_mongodb')
        CacheService.delete_cache('products_list')
        
        return success_response(None, '产品删除成功')
    
    except Exception as e:
        if conn:
            conn.rollback()
        return error_response(f'产品删除失败: {str(e)}', 500)
    finally:
        if conn:
            DatabaseManager.return_postgres_connection(conn)

@bp.route('/search', methods=['GET'])
def search_products():
    """搜索产品"""
    conn = None
    try:
        # 获取搜索参数
        keyword = request.args.get('keyword', '').strip()
        brand = request.args.get('brand', '').strip()
        category_id = request.args.get('category_id', type=int)
        min_price = request.args.get('min_price', type=float)
        max_price = request.args.get('max_price', type=float)
        limit = request.args.get('limit', 50, type=int)
        offset = request.args.get('offset', 0, type=int)
        
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        # 构建查询条件
        conditions = []
        params = []
        
        if keyword:
            conditions.append("(name LIKE %s OR bar_code LIKE %s)")
            params.extend([f'%{keyword}%', f'%{keyword}%'])
        
        if brand:
            conditions.append("brand LIKE %s")
            params.append(f'%{brand}%')
        
        if category_id:
            conditions.append("category_id = %s")
            params.append(category_id)
        
        if min_price is not None:
            conditions.append("unit_price >= %s")
            params.append(min_price)
        
        if max_price is not None:
            conditions.append("unit_price <= %s")
            params.append(max_price)
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        
        # 查询总数
        cursor.execute(f"SELECT COUNT(*) FROM t_product WHERE {where_clause}", params)
        total = cursor.fetchone()[0]
        
        # 查询数据
        params.extend([limit, offset])
        cursor.execute(f"""
            SELECT id, brand, name, category_id, unit_price, units_in_stock
            FROM t_product
            WHERE {where_clause}
            ORDER BY id DESC
            LIMIT %s OFFSET %s
        """, params)
        
        products = []
        for row in cursor.fetchall():
            products.append({
                'id': row[0],
                'brand': row[1],
                'name': row[2],
                'category_id': row[3],
                'unit_price': float(row[4]) if row[4] else None,
                'units_in_stock': row[5]
            })
        
        cursor.close()
        
        return success_response({
            'data': products,
            'total': total,
            'limit': limit,
            'offset': offset
        }, '搜索产品成功')
    
    except Exception as e:
        return error_response(f'搜索产品失败: {str(e)}', 500)
    finally:
        if conn:
            DatabaseManager.return_postgres_connection(conn)
