import pymysql
from typing import Tuple, List, Dict
import pandas as pd


class MySQLHandler:
    def __init__(self, config: Dict):
        self.config = config
        self.conn = None
        self.cursor = None
        self.connect()
        self.create_tables()

    def connect(self):
        """连接MySQL数据库，自动创建不存在的数据库"""
        try:
            # 1. 先连接MySQL服务器（不指定数据库）
            temp_config = self.config.copy()
            db_name = temp_config.pop("database")  # 取出数据库名，临时移除
            self.conn = pymysql.connect(**temp_config)
            self.cursor = self.conn.cursor()

            # 2. 创建数据库（如果不存在）
            create_db_sql = f"CREATE DATABASE IF NOT EXISTS {db_name} DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
            self.cursor.execute(create_db_sql)
            self.conn.commit()

            # 3. 关闭临时连接，重新连接到指定数据库
            self.conn.close()
            self.conn = pymysql.connect(**self.config)
            self.cursor = self.conn.cursor()
            print(f"数据库 {db_name} 连接成功（自动创建，如不存在）")
        except pymysql.Error as e:
            print(f"数据库连接/创建失败：{e}")
            raise

    def create_tables(self):
        """创建测试用例表和测试结果表"""
        # 测试用例表：存储账号、密码、手机号、是否预期通过
        create_case_sql = """
        CREATE TABLE IF NOT EXISTS login_test_cases (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(50) NOT NULL,
            password VARCHAR(20) NOT NULL,
            phone VARCHAR(20) NOT NULL,
            expected_pass TINYINT(1) COMMENT '1=预期通过，0=预期不通过',
            create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """
        # 测试结果表：存储测试用例执行结果
        create_result_sql = """
        CREATE TABLE IF NOT EXISTS login_test_results (
            id INT AUTO_INCREMENT PRIMARY KEY,
            case_id INT NOT NULL,
            actual_pass TINYINT(1) COMMENT '1=实际通过，0=实际不通过',
            error_type VARCHAR(50) COMMENT '错误类型（如手机号错误、密码格式错误）',
            test_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (case_id) REFERENCES login_test_cases(id)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """
        try:
            self.cursor.execute(create_case_sql)
            self.cursor.execute(create_result_sql)
            self.conn.commit()
            print("数据表创建成功")
        except pymysql.Error as e:
            self.conn.rollback()
            print(f"创建表失败：{e}")
            raise

    def insert_test_cases(self, cases: List[Tuple]):
        """批量插入测试用例"""
        insert_sql = """
        INSERT INTO login_test_cases (username, password, phone, expected_pass)
        VALUES (%s, %s, %s, %s)
        """
        try:
            self.cursor.executemany(insert_sql, cases)
            self.conn.commit()
            print(f"成功插入 {self.cursor.rowcount} 条测试用例")
        except pymysql.Error as e:
            self.conn.rollback()
            print(f"插入测试用例失败：{e}")
            raise

    def insert_test_results(self, results: List[Tuple]):
        """批量插入测试结果"""
        insert_sql = """
        INSERT INTO login_test_results (case_id, actual_pass, error_type)
        VALUES (%s, %s, %s)
        """
        try:
            self.cursor.executemany(insert_sql, results)
            self.conn.commit()
            print(f"成功插入 {self.cursor.rowcount} 条测试结果")
        except pymysql.Error as e:
            self.conn.rollback()
            print(f"插入测试结果失败：{e}")
            raise

    def get_all_cases(self) -> pd.DataFrame:
        """获取所有测试用例"""
        query_sql = "SELECT id, username, password, phone, expected_pass FROM login_test_cases"
        try:
            self.cursor.execute(query_sql)
            columns = [desc[0] for desc in self.cursor.description]
            data = self.cursor.fetchall()
            return pd.DataFrame(data, columns=columns)
        except pymysql.Error as e:
            print(f"查询测试用例失败：{e}")
            raise

    def close(self):
        """关闭数据库连接"""
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()
        print("数据库连接已关闭")#import pymysql
from typing import Tuple, List, Dict
import pandas as pd

class MySQLHandler:
    def __init__(self, config: Dict):
        self.config = config
        self.conn = None
        self.cursor = None
        self.connect()
        self.create_tables()

    def connect(self):
        """连接MySQL数据库，自动创建不存在的数据库"""
        try:
            # 1. 先连接MySQL服务器（不指定数据库）
            temp_config = self.config.copy()
            db_name = temp_config.pop("database")  # 取出数据库名，临时移除
            self.conn = pymysql.connect(**temp_config)
            self.cursor = self.conn.cursor()

            # 2. 创建数据库（如果不存在）
            create_db_sql = f"CREATE DATABASE IF NOT EXISTS {db_name} DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
            self.cursor.execute(create_db_sql)
            self.conn.commit()

            # 3. 关闭临时连接，重新连接到指定数据库
            self.conn.close()
            self.conn = pymysql.connect(**self.config)
            self.cursor = self.conn.cursor()
            print(f"数据库 {db_name} 连接成功（自动创建，如不存在）")
        except pymysql.Error as e:
            print(f"数据库连接/创建失败：{e}")
            raise

    def create_tables(self):
        """创建测试用例表和测试结果表"""
        # 测试用例表：存储账号、密码、手机号、是否预期通过
        create_case_sql = """
        CREATE TABLE IF NOT EXISTS login_test_cases (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(50) NOT NULL,
            password VARCHAR(20) NOT NULL,
            phone VARCHAR(20) NOT NULL,
            expected_pass TINYINT(1) COMMENT '1=预期通过，0=预期不通过',
            create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """
        # 测试结果表：存储测试用例执行结果
        create_result_sql = """
        CREATE TABLE IF NOT EXISTS login_test_results (
            id INT AUTO_INCREMENT PRIMARY KEY,
            case_id INT NOT NULL,
            actual_pass TINYINT(1) COMMENT '1=实际通过，0=实际不通过',
            error_type VARCHAR(50) COMMENT '错误类型（如手机号错误、密码格式错误）',
            test_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (case_id) REFERENCES login_test_cases(id)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """
        try:
            self.cursor.execute(create_case_sql)
            self.cursor.execute(create_result_sql)
            self.conn.commit()
            print("数据表创建成功")
        except pymysql.Error as e:
            self.conn.rollback()
            print(f"创建表失败：{e}")
            raise

    def insert_test_cases(self, cases: List[Tuple]):
        """批量插入测试用例"""
        insert_sql = """
        INSERT INTO login_test_cases (username, password, phone, expected_pass)
        VALUES (%s, %s, %s, %s)
        """
        try:
            self.cursor.executemany(insert_sql, cases)
            self.conn.commit()
            print(f"成功插入 {self.cursor.rowcount} 条测试用例")
        except pymysql.Error as e:
            self.conn.rollback()
            print(f"插入测试用例失败：{e}")
            raise

    def insert_test_results(self, results: List[Tuple]):
        """批量插入测试结果"""
        insert_sql = """
        INSERT INTO login_test_results (case_id, actual_pass, error_type)
        VALUES (%s, %s, %s)
        """
        try:
            self.cursor.executemany(insert_sql, results)
            self.conn.commit()
            print(f"成功插入 {self.cursor.rowcount} 条测试结果")
        except pymysql.Error as e:
            self.conn.rollback()
            print(f"插入测试结果失败：{e}")
            raise

    def get_all_cases(self) -> pd.DataFrame:
        """获取所有测试用例"""
        query_sql = "SELECT id, username, password, phone, expected_pass FROM login_test_cases"
        try:
            self.cursor.execute(query_sql)
            columns = [desc[0] for desc in self.cursor.description]
            data = self.cursor.fetchall()
            return pd.DataFrame(data, columns=columns)
        except pymysql.Error as e:
            print(f"查询测试用例失败：{e}")
            raise

    def clear_tables(self):
        """清空测试用例表和测试结果表（重置自增ID）"""
        try:
            self.cursor.execute("SET FOREIGN_KEY_CHECKS=0")
            self.cursor.execute("TRUNCATE TABLE login_test_results")
            self.cursor.execute("TRUNCATE TABLE login_test_cases")
            self.cursor.execute("SET FOREIGN_KEY_CHECKS=1")
            self.conn.commit()
            print("数据库表已清空")
        except pymysql.Error as e:
            self.conn.rollback()
            print(f"清空表失败：{e}")
            raise

    def close(self):
        """关闭数据库连接"""
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()
        print("数据库连接已关闭")