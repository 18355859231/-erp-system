"""
关联数据检查工具类
用于检查删除操作前的数据依赖关系
"""

class RelationshipChecker:
    """关联关系检查器"""
    
    @staticmethod
    def check_product_dependencies(conn, product_id):
        """
        检查产品是否被订单引用
        
        Args:
            conn: 数据库连接
            product_id: 产品ID
            
        Returns:
            tuple: (has_dependencies, message)
        """
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT COUNT(*) FROM t_order_detail 
                WHERE product_id = %s
            """, (product_id,))
            count = cursor.fetchone()[0]
            
            if count > 0:
                return True, f"该产品被{count}个订单引用，无法删除"
            return False, None
        finally:
            cursor.close()
    
    @staticmethod
    def check_category_dependencies(conn, category_id):
        """
        检查分类是否有子分类或关联产品
        
        Args:
            conn: 数据库连接
            category_id: 分类ID
            
        Returns:
            tuple: (has_dependencies, message)
        """
        cursor = conn.cursor()
        try:
            # 检查子分类
            cursor.execute("""
                SELECT COUNT(*) FROM t_category 
                WHERE parent_id = %s
            """, (category_id,))
            child_count = cursor.fetchone()[0]
            
            if child_count > 0:
                return True, f"该分类有{child_count}个子分类，无法删除"
            
            # 检查关联产品
            cursor.execute("""
                SELECT COUNT(*) FROM t_product 
                WHERE category_id = %s
            """, (category_id,))
            product_count = cursor.fetchone()[0]
            
            if product_count > 0:
                return True, f"该分类有{product_count}个关联产品，无法删除"
            
            return False, None
        finally:
            cursor.close()
    
    @staticmethod
    def check_customer_dependencies(conn, customer_id):
        """
        检查客户是否有关联订单
        
        Args:
            conn: 数据库连接
            customer_id: 客户ID
            
        Returns:
            tuple: (has_dependencies, message)
        """
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT COUNT(*) FROM t_order 
                WHERE customer_id = %s
            """, (customer_id,))
            count = cursor.fetchone()[0]
            
            if count > 0:
                return True, f"该客户有{count}个关联订单，无法删除"
            return False, None
        finally:
            cursor.close()
    
    @staticmethod
    def check_employee_dependencies(conn, employee_id):
        """
        检查员工是否有关联订单
        
        Args:
            conn: 数据库连接
            employee_id: 员工ID
            
        Returns:
            tuple: (has_dependencies, message)
        """
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT COUNT(*) FROM t_order 
                WHERE employee_id = %s
            """, (employee_id,))
            count = cursor.fetchone()[0]
            
            if count > 0:
                return True, f"该员工有{count}个关联订单，无法删除"
            return False, None
        finally:
            cursor.close()
    
    @staticmethod
    def check_supplier_dependencies(conn, supplier_id):
        """
        检查供应商是否有关联产品
        
        注意：当前数据库设计中，t_product表没有supplier_id字段，
        因此供应商没有直接的数据依赖关系，可以直接删除。
        
        Args:
            conn: 数据库连接
            supplier_id: 供应商ID
            
        Returns:
            tuple: (has_dependencies, message)
        """
        # 产品表中没有supplier_id字段，供应商没有依赖关系
        return False, None
    
    @staticmethod
    def check_shipper_dependencies(conn, shipper_id):
        """
        检查运输商是否有关联订单
        
        Args:
            conn: 数据库连接
            shipper_id: 运输商ID
            
        Returns:
            tuple: (has_dependencies, message)
        """
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT COUNT(*) FROM t_order 
                WHERE shipper_id = %s
            """, (shipper_id,))
            count = cursor.fetchone()[0]
            
            if count > 0:
                return True, f"该运输商有{count}个关联订单，无法删除"
            return False, None
        finally:
            cursor.close()
    
    @staticmethod
    def check_circular_reference(conn, category_id, new_parent_id):
        """
        检查分类更新是否会造成循环引用
        
        Args:
            conn: 数据库连接
            category_id: 当前分类ID
            new_parent_id: 新的父分类ID
            
        Returns:
            bool: 如果会造成循环引用返回True
        """
        if new_parent_id is None:
            return False
        
        if category_id == new_parent_id:
            return True
        
        cursor = conn.cursor()
        try:
            # 向上追溯父分类链
            current_id = new_parent_id
            visited = set()
            
            while current_id is not None:
                if current_id == category_id:
                    return True  # 发现循环
                
                if current_id in visited:
                    break  # 已经检查过
                
                visited.add(current_id)
                
                cursor.execute("""
                    SELECT parent_id FROM t_category 
                    WHERE id = %s
                """, (current_id,))
                
                result = cursor.fetchone()
                if result:
                    current_id = result[0]
                else:
                    break
            
            return False
        finally:
            cursor.close()
