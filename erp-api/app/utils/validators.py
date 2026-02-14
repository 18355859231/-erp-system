"""
数据验证工具类
提供统一的数据验证方法
"""

class Validator:
    """数据验证器"""
    
    @staticmethod
    def validate_required_fields(data, required_fields):
        """
        验证必填字段
        
        Args:
            data: 要验证的数据字典
            required_fields: 必填字段列表
            
        Raises:
            ValueError: 如果缺少必填字段
        """
        missing = []
        for field in required_fields:
            if field not in data or data[field] is None or data[field] == '':
                missing.append(field)
        
        if missing:
            raise ValueError(f"缺少必填字段: {', '.join(missing)}")
    
    @staticmethod
    def validate_positive_number(value, field_name):
        """
        验证正数
        
        Args:
            value: 要验证的值
            field_name: 字段名称
            
        Raises:
            ValueError: 如果值不是正数
        """
        if value is not None:
            try:
                num_value = float(value)
                if num_value < 0:
                    raise ValueError(f"{field_name}必须为正数")
            except (TypeError, ValueError) as e:
                if "must be" not in str(e):
                    raise ValueError(f"{field_name}必须为有效数字")
    
    @staticmethod
    def validate_non_negative_number(value, field_name):
        """
        验证非负数
        
        Args:
            value: 要验证的值
            field_name: 字段名称
            
        Raises:
            ValueError: 如果值是负数
        """
        if value is not None:
            try:
                num_value = float(value)
                if num_value < 0:
                    raise ValueError(f"{field_name}不能为负数")
            except (TypeError, ValueError) as e:
                if "cannot be" not in str(e):
                    raise ValueError(f"{field_name}必须为有效数字")
    
    @staticmethod
    def validate_foreign_key(conn, table, id_field, id_value):
        """
        验证外键是否存在
        
        Args:
            conn: 数据库连接
            table: 表名
            id_field: ID字段名
            id_value: ID值
            
        Raises:
            ValueError: 如果外键不存在
        """
        if id_value is None:
            return  # 允许空值
        
        cursor = conn.cursor()
        try:
            cursor.execute(f"SELECT 1 FROM {table} WHERE {id_field} = %s", (id_value,))
            if not cursor.fetchone():
                raise ValueError(f"{table}中不存在ID为{id_value}的记录")
        finally:
            cursor.close()
    
    @staticmethod
    def validate_string_length(value, field_name, max_length):
        """
        验证字符串长度
        
        Args:
            value: 要验证的字符串
            field_name: 字段名称
            max_length: 最大长度
            
        Raises:
            ValueError: 如果字符串超过最大长度
        """
        if value and len(str(value)) > max_length:
            raise ValueError(f"{field_name}长度不能超过{max_length}个字符")
    
    @staticmethod
    def validate_email(email):
        """
        验证邮箱格式
        
        Args:
            email: 邮箱地址
            
        Raises:
            ValueError: 如果邮箱格式无效
        """
        if email:
            import re
            pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            if not re.match(pattern, email):
                raise ValueError("邮箱格式无效")
    
    @staticmethod
    def validate_phone(phone):
        """
        验证电话号码格式
        
        Args:
            phone: 电话号码
            
        Raises:
            ValueError: 如果电话号码格式无效
        """
        if phone:
            import re
            # 支持中国大陆手机号和固定电话
            pattern = r'^1[3-9]\d{9}$|^0\d{2,3}-?\d{7,8}$'
            if not re.match(pattern, str(phone).replace(' ', '')):
                raise ValueError("电话号码格式无效")
    
    @staticmethod
    def validate_date_range(start_date, end_date):
        """
        验证日期范围
        
        Args:
            start_date: 开始日期
            end_date: 结束日期
            
        Raises:
            ValueError: 如果日期范围无效
        """
        if start_date and end_date:
            if start_date > end_date:
                raise ValueError("开始日期不能晚于结束日期")
