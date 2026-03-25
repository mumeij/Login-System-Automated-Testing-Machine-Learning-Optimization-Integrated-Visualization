import random
import re
import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from typing import List, Tuple
from case_generator import TestCaseGenerator


class MLTestCaseOptimizer:
    def __init__(self, target_pass_rate: float = 0.5):
        self.target_pass_rate = target_pass_rate
        self.model = LogisticRegression(random_state=42)

    def extract_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """提取特征：用于训练模型的特征工程"""
        features = pd.DataFrame()
        # 特征1：密码长度
        features['pwd_length'] = df['password'].apply(len)
        # 特征2：密码是否含小写字母
        features['pwd_has_lower'] = df['password'].apply(lambda x: 1 if re.search(r'[a-z]', x) else 0)
        # 特征3：密码是否含大写字母
        features['pwd_has_upper'] = df['password'].apply(lambda x: 1 if re.search(r'[A-Z]', x) else 0)
        # 特征4：密码是否含数字
        features['pwd_has_digit'] = df['password'].apply(lambda x: 1 if re.search(r'\d', x) else 0)
        # 特征5：手机号长度
        features['phone_length'] = df['phone'].apply(len)
        # 特征6：手机号是否以1开头
        features['phone_start_with_1'] = df['phone'].apply(lambda x: 1 if x.startswith('1') else 0)
        return features

    def train_model(self, df: pd.DataFrame):
        """训练模型：预测用例是否通过"""
        X = self.extract_features(df)
        y = df['expected_pass']
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        self.model.fit(X_train, y_train)
        y_pred = self.model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        print(f"模型训练完成，准确率：{accuracy:.2f}")

    def optimize_cases(self, generator: TestCaseGenerator, num: int) -> List[Tuple]:
        """生成优化后的测试用例，控制通过率在目标值附近"""
        optimized_cases = []
        pass_count = 0

        while len(optimized_cases) < num:
            # 生成单条基础用例
            username = generator.generate_username()
            is_pwd_valid = random.choice([True, False])
            is_phone_valid = random.choice([True, False])
            password = generator.generate_valid_password() if is_pwd_valid else generator.generate_invalid_password()
            phone = generator.generate_valid_phone() if is_phone_valid else generator.generate_invalid_phone()
            expected_pass = 1 if (is_pwd_valid and is_phone_valid) else 0

            # 用模型预测该用例是否通过
            case_df = pd.DataFrame([{
                "password": password,
                "phone": phone,
                "expected_pass": expected_pass
            }])
            X = self.extract_features(case_df)
            pred_pass = self.model.predict(X)[0]

            # 动态调整：如果当前通过率低于目标，优先保留通过的用例；反之则保留不通过的
            current_pass_rate = pass_count / len(optimized_cases) if optimized_cases else 0
            if (current_pass_rate < self.target_pass_rate and pred_pass == 1) or \
                    (current_pass_rate >= self.target_pass_rate and pred_pass == 0):
                optimized_cases.append((username, password, phone, expected_pass))
                if pred_pass == 1:
                    pass_count += 1

        # 最终通过率校验
        final_pass_rate = pass_count / num
        print(f"优化后测试用例通过率：{final_pass_rate:.2f}（目标：{self.target_pass_rate}）")
        return optimized_cases