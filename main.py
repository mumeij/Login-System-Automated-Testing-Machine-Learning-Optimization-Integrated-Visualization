from config import DB_CONFIG, TEST_CASE_NUM, TARGET_PASS_RATE
from db_handler import MySQLHandler
from case_generator import TestCaseGenerator
from ml_optimizer import MLTestCaseOptimizer
from login_system import LoginSystem
from test_executor import TestExecutor

def main():
    # 1. 初始化数据库连接
    db_handler = MySQLHandler(DB_CONFIG)

    # 2. 生成基础测试用例（用于训练模型）
    generator = TestCaseGenerator()
    base_cases_df = generator.generate_base_cases(TEST_CASE_NUM)

    # 3. 机器学习优化测试用例
    optimizer = MLTestCaseOptimizer(TARGET_PASS_RATE)
    optimizer.train_model(base_cases_df)  # 用基础用例训练模型
    optimized_cases = optimizer.optimize_cases(generator, TEST_CASE_NUM)

    # 4. 清空数据库旧数据
    db_handler.clear_tables()

    # 5. 将优化后的用例插入数据库
    db_handler.insert_test_cases(optimized_cases)

    # 6. 执行登录测试
    executor = TestExecutor(db_handler, LoginSystem())
    test_results_df = executor.run_tests()

    # 7. 测试结果可视化
    executor.visualize_results(test_results_df)

    # 8. 关闭数据库连接
    db_handler.close()

    # 输出核心测试结论
    total_cases = len(test_results_df)
    pass_cases = test_results_df['actual_pass'].sum()
    fail_cases = total_cases - pass_cases
    consistency_rate = (test_results_df['expected_pass'] == test_results_df['actual_pass']).mean()

    print("\n===== 登录测试总结 =====")
    print(f"总测试用例数：{total_cases}")
    print(f"登录成功数：{pass_cases}（{pass_cases/total_cases:.2f}）")
    print(f"登录失败数：{fail_cases}（{fail_cases/total_cases:.2f}）")
    print(f"预期与实际结果一致率：{consistency_rate:.2f}")

if __name__ == "__main__":
    main()