from typing import Tuple
from case_generator import TestCaseGenerator

class LoginSystem:
    @staticmethod
    def login(username: str, password: str, phone: str) -> Tuple[bool, str]:
        """
        模拟登录逻辑：验证输入规则，返回是否成功+错误类型
        :return: (是否成功, 错误类型)
        """
        # 验证手机号
        if not TestCaseGenerator.validate_phone(phone):
            return False, "手机号错误（非11位数字或不以1开头）"
        # 验证密码
        if not TestCaseGenerator.validate_password(password):
            return False, "密码错误（7-12位，需包含大小写字母和数字）"
        # 账号不做额外验证（仅示例）
        return True, "登录成功"