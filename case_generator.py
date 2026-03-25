import random
import string
import re
import pandas as pd
from typing import List, Dict


class TestCaseGenerator:
    # 密码规则：7-12位，包含大小写字母+数字
    PWD_PATTERN = re.compile(r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{7,12}$')
    # 手机号规则：11位数字，以1开头
    PHONE_PATTERN = re.compile(r'^1\d{10}$')

    @staticmethod
    def validate_phone(phone: str) -> bool:
        """验证手机号是否符合规则"""
        return bool(TestCaseGenerator.PHONE_PATTERN.match(phone))

    @staticmethod
    def validate_password(pwd: str) -> bool:
        """验证密码是否符合规则"""
        return bool(TestCaseGenerator.PWD_PATTERN.match(pwd))

    @staticmethod
    def generate_valid_phone() -> str:
        """生成符合规则的手机号（11位，以1开头）"""
        return '1' + ''.join(random.choices(string.digits, k=10))

    @staticmethod
    def generate_invalid_phone() -> str:
        """生成不符合规则的手机号（长度≠11 或 不以1开头）"""
        choice = random.choice([0, 1])
        if choice == 0:
            # 长度≠11
            return ''.join(random.choices(string.digits, k=random.choice([8, 9, 10, 12, 13])))
        else:
            # 以非1开头，长度11
            return random.choice(['2', '3', '4', '5', '6', '7', '8', '9']) + ''.join(
                random.choices(string.digits, k=10))

    @staticmethod
    def generate_valid_password() -> str:
        """生成符合规则的密码（7-12位，含大小写+数字）"""
        length = random.randint(7, 12)
        # 必须包含的字符：小写、大写、数字
        lower = random.choice(string.ascii_lowercase)
        upper = random.choice(string.ascii_uppercase)
        digit = random.choice(string.digits)
        # 剩余字符随机填充
        remaining = length - 3
        other_chars = random.choices(string.ascii_letters + string.digits, k=remaining)
        # 打乱顺序
        pwd_chars = [lower, upper, digit] + other_chars
        random.shuffle(pwd_chars)
        return ''.join(pwd_chars)

    @staticmethod
    def generate_invalid_password() -> str:
        """生成不符合规则的密码（长度不符 或 缺少大小写/数字）"""
        choice = random.choice([0, 1, 2, 3])
        if choice == 0:
            # 长度<7
            length = random.randint(1, 6)
            return ''.join(random.choices(string.ascii_letters + string.digits, k=length))
        elif choice == 1:
            # 长度>12
            length = random.randint(13, 18)
            return ''.join(random.choices(string.ascii_letters + string.digits, k=length))
        elif choice == 2:
            # 只有小写+数字，无大写
            length = random.randint(7, 12)
            return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))
        else:
            # 只有大写+小写，无数字
            length = random.randint(7, 12)
            return ''.join(random.choices(string.ascii_letters, k=length))

    @staticmethod
    def generate_username() -> str:
        """生成随机账号（字母+数字，5-10位）"""
        length = random.randint(5, 10)
        return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

    def generate_base_cases(self, num: int) -> pd.DataFrame:
        """生成基础测试用例（无优化，随机生成）"""
        cases = []
        for _ in range(num):
            username = self.generate_username()
            # 随机决定是否生成有效密码/手机号
            is_pwd_valid = random.choice([True, False])
            is_phone_valid = random.choice([True, False])

            password = self.generate_valid_password() if is_pwd_valid else self.generate_invalid_password()
            phone = self.generate_valid_phone() if is_phone_valid else self.generate_invalid_phone()
            # 预期通过：密码和手机号都有效
            expected_pass = 1 if (is_pwd_valid and is_phone_valid) else 0

            cases.append({
                "username": username,
                "password": password,
                "phone": phone,
                "expected_pass": expected_pass,
                "pwd_valid": is_pwd_valid,
                "phone_valid": is_phone_valid
            })
        return pd.DataFrame(cases)