from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from datetime import datetime
from app.utils.db_utils import DatabaseManager
from app.utils.response import success_response, error_response
from app.utils.validators import Validator

bp = Blueprint('orders', __name__, url_prefix='/api/orders')

def generate_order_id():
    """生成订单ID（格式：YYYYMMDDNNNN）"""
    now = datetime.now()
    date_part = now.strftime('%Y%m%d')
    
    # 查询当天已有订单数
    conn = DatabaseManager.get_postgres_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT COUNT(*) FROM t_order 
        WHERE id LIKE %s
    """, (f'{date_part}%',))
    count = cursor.fetchone()[0]
    cursor.close()
    
    # 生成序号
    seq = str(count + 1).zfill(4)
    return f'{date_part}{seq}'

@bp.route('', methods=['GET', 'POST'])
@jwt_required()
def orders():
    """获取订单列表或创建订单"""
    if request.method == 'GET':
        # 获取订单列表
        try:
            # 获取查询参数
            page = int(request.args.get('page', 1))
            page_size = int(request.args.get('page_size', 10))
            source = request.args.get('source', 'postgres')
            
            if source == 'mongodb':
                # 从MongoDB查询
                db = DatabaseManager.get_mongodb_connection()
                skip = (page - 1) * page_size
                
                orders_cursor = db.orders.find().skip(skip).limit(page_size)
                orders_list = []
                
                for order in orders_cursor:
                    order_data = {
                        'id': order['_id'],
                        'order_date': order.get('orderDate').isoformat() if order.get('orderDate') else None,
                        'arrival_date': order.get('arrivalDate').isoformat() if order.get('arrivalDate') else None,
                    }
                    
                    if 'customer' in order:
                        order_data['customer_id'] = order['customer'].get('id')
                    if 'employee' in order:
                        order_data['employee_id'] = order['employee'].get('id')
                    if 'shipInfo' in order:
                        order_data['freight'] = float(order['shipInfo'].get('freight', 0))
                        order_data['contact'] = order['shipInfo'].get('contact')
                    
                    orders_list.append(order_data)
                
                total = db.orders.count_documents({})
                
                return success_response({
                    'data': orders_list,
                    'total': total,
                    'page': page,
                    'page_size': page_size
                }, '获取订单列表成功（MongoDB）')
            else:
                # 从PostgreSQL查询
                limit = request.args.get('limit', 50, type=int)
                offset = request.args.get('offset', 0, type=int)
                
                conn = DatabaseManager.get_postgres_connection()
                cursor = conn.cursor()
                
                # 查询总数
                cursor.execute("SELECT COUNT(*) FROM t_order")
                total = cursor.fetchone()[0]
                
                # 查询订单列表
                cursor.execute("""
                    SELECT id, customer_id, employee_id, order_date, 
                           arrival_date, freight, contact, phone
                    FROM t_order
                    ORDER BY order_date DESC
                    LIMIT %s OFFSET %s
                """, (limit, offset))
                
                orders_list = []
                for row in cursor.fetchall():
                    orders_list.append({
                        'id': row[0],
                        'customer_id': row[1],
                        'employee_id': row[2],
                        'order_date': row[3].isoformat() if row[3] else None,
                        'arrival_date': row[4].isoformat() if row[4] else None,
                        'freight': float(row[5]) if row[5] else None,
                        'contact': row[6],
                        'phone': row[7]
                    })
                
                cursor.close()
                
                return success_response({
                    'data': orders_list,
                    'total': total,
                    'limit': limit,
                    'offset': offset
                }, '获取订单列表成功（PostgreSQL）')
        
        except Exception as e:
            return error_response(f'获取订单列表失败: {str(e)}', 500)
    
    else:  # POST
        # 创建订单
        return create_order()

def create_order():
    """创建订单"""
    conn = None
    try:
        data = request.get_json()
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        # 验证客户是否存在
        customer_id = data.get('customer_id')
        if not customer_id:
            return error_response('客户ID不能为空', 400)
        
        cursor.execute("SELECT id FROM t_customer WHERE id = %s", (customer_id,))
        if not cursor.fetchone():
            cursor.close()
            return error_response(f'客户ID {customer_id} 不存在', 400)
        
        # 验证员工是否存在
        employee_id = data.get('employee_id')
        if not employee_id:
            return error_response('员工ID不能为空', 400)
        
        cursor.execute("SELECT id FROM t_employee WHERE id = %s", (employee_id,))
        if not cursor.fetchone():
            cursor.close()
            return error_response(f'员工ID {employee_id} 不存在', 400)
        
        # 如果有运输商ID，验证运输商是否存在
        shipper_id = data.get('shipper_id')
        if shipper_id:
            cursor.execute("SELECT id FROM t_shipper WHERE id = %s", (shipper_id,))
            if not cursor.fetchone():
                cursor.close()
                return error_response(f'运输商ID {shipper_id} 不存在', 400)
        
        # 验证订单商品
        items = data.get('items', [])
        if not items:
            cursor.close()
            return error_response('订单必须包含至少一个商品', 400)
        
        # 验证所有产品是否存在
        for item in items:
            product_id = item.get('product_id')
            if not product_id:
                cursor.close()
                return error_response('商品ID不能为空', 400)
            
            cursor.execute("SELECT id FROM t_product WHERE id = %s", (product_id,))
            if not cursor.fetchone():
                cursor.close()
                return error_response(f'产品ID {product_id} 不存在', 400)
        
        # 生成订单ID
        order_id = generate_order_id()
        
        # 插入订单主表
        cursor.execute("""
            INSERT INTO t_order (id, customer_id, employee_id, order_date, 
                                arrival_date, shipper_id, freight, contact, 
                                phone, ship_address, tracking_number)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            order_id,
            customer_id,
            employee_id,
            data.get('order_date', datetime.now()),
            data.get('arrival_date'),
            shipper_id,
            data.get('freight', 0),
            data.get('contact'),
            data.get('phone'),
            data.get('ship_address'),
            data.get('tracking_number')
        ))
        
        # 插入订单明细
        for item in items:
            cursor.execute("""
                INSERT INTO t_order_detail (order_id, product_id, unit_price, 
                                           actual_unit_price, quantity, discount)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                order_id,
                item.get('product_id'),
                item.get('unit_price'),
                item.get('actual_unit_price'),
                item.get('quantity'),
                item.get('discount', 0.0)
            ))
        
        conn.commit()
        cursor.close()
        
        # MongoDB实现
        try:
            db = DatabaseManager.get_mongodb_connection()
            order_doc = {
                '_id': order_id,
                'orderDate': data.get('order_date', datetime.now()),
                'arrivalDate': data.get('arrival_date'),
                'shipInfo': {
                    'contact': data.get('contact'),
                    'phone': data.get('phone'),
                    'shipAddress': data.get('ship_address'),
                    'trackingNumber': data.get('tracking_number'),
                    'freight': float(data.get('freight', 0.0)),
                    'shipper': {
                        'id': shipper_id
                    } if shipper_id else None
                },
                'customer': {
                    'id': customer_id
                },
                'employee': {
                    'id': employee_id
                },
                'details': [
                    {
                        'orderId': order_id,
                        'unitPrice': float(item.get('unit_price', 0)),
                        'actualUnitPrice': float(item.get('actual_unit_price', 0)),
                        'quantity': item.get('quantity'),
                        'discount': float(item.get('discount', 0.0)),
                        'product': {
                            'id': item.get('product_id')
                        }
                    }
                    for item in items
                ]
            }
            db.orders.insert_one(order_doc)
        except Exception as mongo_error:
            print(f"MongoDB写入失败: {mongo_error}")
        
        return success_response({'id': order_id}, '订单创建成功', 201)
    
    except Exception as e:
        if conn:
            conn.rollback()
        return error_response(f'订单创建失败: {str(e)}', 500)
    finally:
        if conn:
            DatabaseManager.return_postgres_connection(conn)

def get_order_mongodb(order_id):
    """从MongoDB获取订单信息"""
    try:
        db = DatabaseManager.get_mongodb_connection()
        # 查询订单文档（使用_id字段）
        order = db.orders.find_one({'_id': order_id})
        if not order:
            return None
        # 转换为统一格式（snake_case）以保持API一致性
        result = {
            'id': order['_id'],
            'order_date': order.get('orderDate').isoformat() if order.get('orderDate') else None,
            'arrival_date': order.get('arrivalDate').isoformat() if order.get('arrivalDate') else None,
            'ship_date': order.get('shipDate').isoformat() if order.get('shipDate') else None
        }
        # 提取customer信息
        if 'customer' in order:
            result['customer_id'] = order['customer'].get('id')
        # 提取employee信息
        if 'employee' in order:
            result['employee_id'] = order['employee'].get('id')
        # 提取shipInfo信息
        if 'shipInfo' in order:
            ship_info = order['shipInfo']
            result['contact'] = ship_info.get('contact')
            result['phone'] = ship_info.get('phone')
            result['ship_address'] = ship_info.get('shipAddress')
            result['ship_province'] = ship_info.get('shipProvince')
            result['ship_city'] = ship_info.get('shipCity')
            result['ship_region'] = ship_info.get('shipRegion')
            result['tracking_number'] = ship_info.get('trackingNumber')
            result['freight'] = float(ship_info.get('freight', 0))
            if 'shipper' in ship_info:
                result['shipper_id'] = ship_info['shipper'].get('id')
        # 提取details信息
        if 'details' in order:
            result['items'] = [
                {
                    'product_id': detail.get('product', {}).get('id'),
                    'unit_price': float(detail.get('unitPrice', 0)),
                    'actual_unit_price': float(detail.get('actualUnitPrice', 0)),
                    'quantity': detail.get('quantity'),
                    'discount': float(detail.get('discount', 0))
                }
                for detail in order['details']
            ]
        return result
    
    except Exception as e:
        raise Exception(f'MongoDB查询失败: {str(e)}')

@bp.route('/<string:order_id>', methods=['GET'])
def get_order(order_id):
    """获取订单详情"""
    try:
        # 获取查询来源参数（默认从PostgreSQL查询）
        source = request.args.get('source', 'postgres')
        if source == 'mongodb':
            # 从MongoDB查询
            order = get_order_mongodb(order_id)
            if not order:
                return error_response('订单不存在', 404)
            return success_response(order, '获取订单信息成功（MongoDB）')
        else:
            # 从PostgreSQL查询
            conn = DatabaseManager.get_postgres_connection()
            cursor = conn.cursor()
            # 查询订单主表
            cursor.execute("""
                SELECT id, customer_id, employee_id, order_date, arrival_date, 
                       ship_date, shipper_id, tracking_number, freight, contact, 
                       phone, ship_address, ship_province, ship_city, ship_region
                FROM t_order WHERE id = %s
            """, (order_id,))
            
            row = cursor.fetchone()
            if not row:
                return error_response('订单不存在', 404)
            order = {
                'id': row[0],
                'customer_id': row[1],
                'employee_id': row[2],
                'order_date': row[3].isoformat() if row[3] else None,
                'arrival_date': row[4].isoformat() if row[4] else None,
                'ship_date': row[5].isoformat() if row[5] else None,
                'shipper_id': row[6],
                'tracking_number': row[7],
                'freight': float(row[8]) if row[8] else None,
                'contact': row[9],
                'phone': row[10],
                'ship_address': row[11],
                'ship_province': row[12],
                'ship_city': row[13],
                'ship_region': row[14]
            }
            # 查询订单明细
            cursor.execute("""
                SELECT id, product_id, unit_price, actual_unit_price, quantity, discount
                FROM t_order_detail WHERE order_id = %s
            """, (order_id,))
            items = []
            for item_row in cursor.fetchall():
                items.append({
                    'id': item_row[0],
                    'product_id': item_row[1],
                    'unit_price': float(item_row[2]) if item_row[2] else None,
                    'actual_unit_price': float(item_row[3]) if item_row[3] else None,
                    'quantity': item_row[4],
                    'discount': float(item_row[5]) if item_row[5] else None
                })
            order['items'] = items
            cursor.close()
            
            return success_response(order, '获取订单信息成功（PostgreSQL）')
    
    except Exception as e:
        return error_response(f'获取订单信息失败: {str(e)}', 500)

@bp.route('/<string:order_id>', methods=['PUT'])
@jwt_required()
def update_order(order_id):
    """更新订单信息"""
    try:
        data = request.get_json()
        
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        # 检查订单是否存在
        cursor.execute("SELECT id FROM t_order WHERE id = %s", (order_id,))
        if not cursor.fetchone():
            cursor.close()
            return error_response('订单不存在', 404)
        
        # 构建更新SQL
        update_fields = []
        update_values = []
        
        field_mapping = {
            'ship_date': 'ship_date',
            'arrival_date': 'arrival_date',
            'freight': 'freight',
            'contact': 'contact',
            'phone': 'phone',
            'ship_address': 'ship_address',
            'ship_province': 'ship_province',
            'ship_city': 'ship_city',
            'ship_region': 'ship_region',
            'tracking_number': 'tracking_number',
            'shipper_id': 'shipper_id'
        }
        
        for key, db_field in field_mapping.items():
            if key in data:
                update_fields.append(f"{db_field} = %s")
                update_values.append(data[key])
        
        if not update_fields:
            cursor.close()
            return error_response('没有要更新的字段', 400)
        
        update_values.append(order_id)
        sql = f"UPDATE t_order SET {', '.join(update_fields)} WHERE id = %s"
        
        cursor.execute(sql, update_values)
        conn.commit()
        cursor.close()
        
        # MongoDB更新
        try:
            db = DatabaseManager.get_mongodb_connection()
            mongo_update = {}
            
            if 'ship_date' in data:
                mongo_update['shipDate'] = data['ship_date']
            if 'arrival_date' in data:
                mongo_update['arrivalDate'] = data['arrival_date']
            if 'freight' in data or 'contact' in data or 'phone' in data:
                ship_info_update = {}
                if 'freight' in data:
                    ship_info_update['shipInfo.freight'] = float(data['freight'])
                if 'contact' in data:
                    ship_info_update['shipInfo.contact'] = data['contact']
                if 'phone' in data:
                    ship_info_update['shipInfo.phone'] = data['phone']
                if 'ship_address' in data:
                    ship_info_update['shipInfo.shipAddress'] = data['ship_address']
                if 'ship_province' in data:
                    ship_info_update['shipInfo.shipProvince'] = data['ship_province']
                if 'ship_city' in data:
                    ship_info_update['shipInfo.shipCity'] = data['ship_city']
                if 'ship_region' in data:
                    ship_info_update['shipInfo.shipRegion'] = data['ship_region']
                if 'tracking_number' in data:
                    ship_info_update['shipInfo.trackingNumber'] = data['tracking_number']
                if 'shipper_id' in data:
                    ship_info_update['shipInfo.shipper.id'] = data['shipper_id']
                mongo_update.update(ship_info_update)
            
            if mongo_update:
                db.orders.update_one({'_id': order_id}, {'$set': mongo_update})
        except Exception as mongo_error:
            print(f"MongoDB更新失败: {mongo_error}")
        
        return success_response(None, '订单更新成功')
    
    except Exception as e:
        if conn:
            conn.rollback()
        return error_response(f'订单更新失败: {str(e)}', 500)

@bp.route('/<string:order_id>', methods=['DELETE'])
@jwt_required()
def cancel_order(order_id):
    """取消订单（软删除）"""
    try:
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        # 检查订单是否存在
        cursor.execute("SELECT id, ship_date FROM t_order WHERE id = %s", (order_id,))
        result = cursor.fetchone()
        
        if not result:
            cursor.close()
            return error_response('订单不存在', 404)
        
        # 检查订单是否已发货
        if result[1]:
            cursor.close()
            return error_response('订单已发货，无法取消', 409)
        
        # 删除订单明细
        cursor.execute("DELETE FROM t_order_detail WHERE order_id = %s", (order_id,))
        
        # 删除订单
        cursor.execute("DELETE FROM t_order WHERE id = %s", (order_id,))
        
        conn.commit()
        cursor.close()
        
        # MongoDB删除
        try:
            db = DatabaseManager.get_mongodb_connection()
            db.orders.delete_one({'_id': order_id})
        except Exception as mongo_error:
            print(f"MongoDB删除失败: {mongo_error}")
        
        return success_response(None, '订单取消成功')
    
    except Exception as e:
        if conn:
            conn.rollback()
        return error_response(f'订单取消失败: {str(e)}', 500)

@bp.route('/search', methods=['GET'])
def search_orders():
    """搜索订单"""
    try:
        # 获取搜索参数
        order_id = request.args.get('order_id', '').strip()
        customer_id = request.args.get('customer_id', type=int)
        employee_id = request.args.get('employee_id', '').strip()
        start_date = request.args.get('start_date', '').strip()
        end_date = request.args.get('end_date', '').strip()
        limit = request.args.get('limit', 50, type=int)
        offset = request.args.get('offset', 0, type=int)
        
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        
        # 构建查询条件
        conditions = []
        params = []
        
        if order_id:
            conditions.append("id LIKE %s")
            params.append(f'%{order_id}%')
        
        if customer_id:
            conditions.append("customer_id = %s")
            params.append(customer_id)
        
        if employee_id:
            conditions.append("employee_id = %s")
            params.append(employee_id)
        
        if start_date:
            conditions.append("order_date >= %s")
            params.append(start_date)
        
        if end_date:
            conditions.append("order_date <= %s")
            params.append(end_date)
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        
        # 查询总数
        cursor.execute(f"SELECT COUNT(*) FROM t_order WHERE {where_clause}", params)
        total = cursor.fetchone()[0]
        
        # 查询数据
        params.extend([limit, offset])
        cursor.execute(f"""
            SELECT id, customer_id, employee_id, order_date, 
                   arrival_date, freight, contact, phone
            FROM t_order
            WHERE {where_clause}
            ORDER BY order_date DESC
            LIMIT %s OFFSET %s
        """, params)
        
        orders = []
        for row in cursor.fetchall():
            orders.append({
                'id': row[0],
                'customer_id': row[1],
                'employee_id': row[2],
                'order_date': row[3].isoformat() if row[3] else None,
                'arrival_date': row[4].isoformat() if row[4] else None,
                'freight': float(row[5]) if row[5] else None,
                'contact': row[6],
                'phone': row[7]
            })
        
        cursor.close()
        
        return success_response({
            'data': orders,
            'total': total,
            'limit': limit,
            'offset': offset
        }, '搜索订单成功')
    
    except Exception as e:
        return error_response(f'搜索订单失败: {str(e)}', 500)
