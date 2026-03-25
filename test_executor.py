import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from typing import List, Tuple
from db_handler import MySQLHandler
from login_system import LoginSystem
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import webbrowser
import os


class TestExecutor:
    def __init__(self, db_handler: MySQLHandler, login_system: LoginSystem):
        self.db_handler = db_handler
        self.login_system = login_system

    def run_tests(self) -> pd.DataFrame:
        """执行所有测试用例，记录结果"""
        # 获取所有测试用例
        cases_df = self.db_handler.get_all_cases()
        test_results = []

        for _, row in cases_df.iterrows():
            case_id = row['id']
            username = row['username']
            password = row['password']
            phone = row['phone']

            # 执行登录测试
            actual_pass, error_type = self.login_system.login(username, password, phone)
            test_results.append((case_id, 1 if actual_pass else 0, error_type))

        # 插入测试结果到数据库
        self.db_handler.insert_test_results(test_results)

        # 转换为DataFrame便于分析
        results_df = pd.DataFrame(test_results, columns=['case_id', 'actual_pass', 'error_type'])
        combined_df = pd.merge(cases_df, results_df, left_on='id', right_on='case_id')
        return combined_df

    @staticmethod
    def visualize_results(df: pd.DataFrame):
        """测试结果可视化：生成包含统计信息的HTML页面，密码长度分布改为折线图"""
        # 计算统计信息
        total_cases = len(df)
        consistent = (df['expected_pass'] == df['actual_pass']).sum()
        inconsistent = total_cases - consistent
        consistency_rate = consistent / total_cases if total_cases > 0 else 0

        # 通过率（用于图表）
        expected_pass_rate = df['expected_pass'].mean()
        actual_pass_rate = df['actual_pass'].mean()

        # 生成不一致用例详情页面
        inconsistent_df = df[df['expected_pass'] != df['actual_pass']].copy()
        if len(inconsistent_df) > 0:
            display_cols = ['id', 'username', 'password', 'phone', 'expected_pass', 'actual_pass', 'error_type']
            html_table = inconsistent_df[display_cols].to_html(index=False, classes='table table-striped', border=0)
            html_content = f"""
            <html>
            <head><title>不一致用例详情</title>
            <style>
                body {{ font-family: SimHei, sans-serif; margin: 20px; }}
                table {{ border-collapse: collapse; width: 100%; }}
                th, td {{ padding: 8px; text-align: left; border-bottom: 1px solid #ddd; }}
                th {{ background-color: #f2f2f2; }}
            </style>
            </head>
            <body>
            <h2>预期与实际结果不一致的测试用例</h2>
            {html_table}
            </body>
            </html>
            """
        else:
            html_content = """
            <html>
            <head><title>不一致用例详情</title></head>
            <body><h2>没有预期与实际结果不一致的用例</h2></body>
            </html>
            """
        with open('inconsistent_cases.html', 'w', encoding='utf-8') as f:
            f.write(html_content)

        # 计算密码长度分布（折线图数据）
        df['pwd_length'] = df['password'].apply(len)
        success_len = df[df['actual_pass'] == 1]['pwd_length'].value_counts().sort_index()
        fail_len = df[df['actual_pass'] == 0]['pwd_length'].value_counts().sort_index()
        # 获取所有可能的长度值
        all_lengths = sorted(set(success_len.index) | set(fail_len.index))
        if all_lengths:
            len_range = list(range(min(all_lengths), max(all_lengths) + 1))
        else:
            len_range = []
        success_counts = [success_len.get(l, 0) for l in len_range]
        fail_counts = [fail_len.get(l, 0) for l in len_range]

        # 创建subplot
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=("登录测试通过率对比", "登录失败错误类型分布",
                            "预期结果与实际结果一致性", "密码长度与登录结果关系"),
            specs=[[{'type': 'bar'}, {'type': 'pie'}],
                   [{'type': 'bar'}, {'type': 'scatter'}]]
        )

        # 1. 通过率对比
        fig.add_trace(
            go.Bar(x=['预期通过率', '实际通过率'], y=[expected_pass_rate, actual_pass_rate],
                   marker_color=['#66b3ff', '#ff9999'], text=[f'{expected_pass_rate:.2f}', f'{actual_pass_rate:.2f}'],
                   textposition='outside'),
            row=1, col=1
        )
        fig.update_yaxes(range=[0, 1], row=1, col=1)

        # 2. 错误类型分布
        fail_df = df[df['actual_pass'] == 0]
        if len(fail_df) > 0:
            error_counts = fail_df['error_type'].value_counts()
            fig.add_trace(
                go.Pie(labels=error_counts.index, values=error_counts.values, hole=0.3),
                row=1, col=2
            )
        else:
            fig.add_annotation(row=1, col=2, text="无登录失败用例",
                               showarrow=False, font=dict(size=20), xref='paper', yref='paper', x=0.5, y=0.5)

        # 3. 一致性条形图
        fig.add_trace(
            go.Bar(x=['一致', '不一致'], y=[consistent, inconsistent],
                   marker_color=['#99ff99', '#ff6666'], text=[consistent, inconsistent],
                   textposition='outside'),
            row=2, col=1
        )

        # 4. 密码长度折线图
        if success_counts:
            fig.add_trace(
                go.Scatter(x=len_range, y=success_counts, mode='lines+markers',
                           name='登录成功', line=dict(color='green'), marker=dict(symbol='circle')),
                row=2, col=2
            )
        else:
            fig.add_trace(
                go.Scatter(x=[], y=[], mode='lines', name='登录成功', line=dict(color='green')),
                row=2, col=2
            )
        if fail_counts:
            fig.add_trace(
                go.Scatter(x=len_range, y=fail_counts, mode='lines+markers',
                           name='登录失败', line=dict(color='red'), marker=dict(symbol='x')),
                row=2, col=2
            )
        else:
            fig.add_trace(
                go.Scatter(x=[], y=[], mode='lines', name='登录失败', line=dict(color='red')),
                row=2, col=2
            )

        # 更新布局
        fig.update_layout(
            title_text="登录测试结果分析",
            font=dict(family="SimHei, sans-serif", size=12),
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            barmode='group'
        )

        # 设置轴标题
        fig.update_xaxes(title_text="密码长度", row=2, col=2)
        fig.update_yaxes(title_text="用例数量", row=2, col=2)

        # 获取plotly的HTML div（不含完整HTML头）
        plot_div = fig.to_html(include_plotlyjs='cdn', full_html=False)

        # 生成主页面HTML（包含统计信息）
        main_html = f"""
        <html>
        <head><title>登录测试结果</title>
        <style>
            body {{ font-family: SimHei, sans-serif; margin: 20px; }}
            .stats {{ display: flex; justify-content: space-around; background-color: #f0f0f0; padding: 15px; border-radius: 8px; margin-bottom: 20px; }}
            .stat-item {{ text-align: center; }}
            .stat-value {{ font-size: 24px; font-weight: bold; }}
            .stat-label {{ font-size: 14px; color: #666; }}
            a {{ text-decoration: none; color: inherit; }}
            a:hover {{ text-decoration: underline; }}
        </style>
        </head>
        <body>
        <div class="stats">
            <div class="stat-item">
                <div class="stat-value">{total_cases}</div>
                <div class="stat-label">总用例数</div>
            </div>
            <div class="stat-item">
                <div class="stat-value">{consistent}</div>
                <div class="stat-label">预期与实际一致用例数</div>
            </div>
            <div class="stat-item">
                <div class="stat-value"><a href="inconsistent_cases.html" target="_blank">{inconsistent}</a></div>
                <div class="stat-label">预期与实际不一致用例数</div>
            </div>
            <div class="stat-item">
                <div class="stat-value">{consistency_rate:.2%}</div>
                <div class="stat-label">一致率</div>
            </div>
        </div>
        {plot_div}
        </body>
        </html>
        """

        with open('login_test_results.html', 'w', encoding='utf-8') as f:
            f.write(main_html)

        # 在默认浏览器中打开主页面
        webbrowser.open('file://' + os.path.realpath('login_test_results.html'))
        print("测试结果可视化主页面已保存为 login_test_results.html")
        if len(inconsistent_df) > 0:
            print("不一致用例详情页面已保存为 inconsistent_cases.html，点击主页面中的不一致用例数可查看")