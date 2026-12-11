from flask import Flask, render_template, redirect, request, flash, session, url_for, jsonify
from flask_wtf import FlaskForm
from wtforms import SubmitField, StringField, PasswordField
from wtforms.validators import DataRequired
from flask_bootstrap import Bootstrap
from random import *
import pandas as pd
import matplotlib
# 必须在导入pyplot之前设置后端
matplotlib.use('Agg')  # 使用非GUI后端
import matplotlib.pyplot as plt
import numpy as np
import re
from datetime import datetime
import os
import base64
from io import BytesIO

# 数据库
from database import *
DATABASE = 'users.db'
connect(DATABASE)

# 网页
app = Flask(__name__)
bootstrap = Bootstrap(app)
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY") or __import__("secrets").token_hex(32)

# 其余代码保持不变...

class LoginForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired("用户名不能为空")])
    password = PasswordField("Password", validators=[DataRequired("密码不能为空")])
    submit = SubmitField("Submit")

class RegisterForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired("用户名不能为空")])
    password = PasswordField("Password", validators=[DataRequired("密码不能为空")])
    password2 = PasswordField("Password", validators=[DataRequired("确认密码不能为空")])
    submit = SubmitField("Submit")

# 数据分析类 (保持您提供的完整DataAnalyzer类)
class DataAnalyzer:
    def __init__(self):
        self.df = None
        
    def load_and_analyze(self, file_path='data.xlsx'):
        """加载数据并进行分析"""
        try:
            # 检查文件是否存在
            if not os.path.exists(file_path):
                print(f"文件不存在: {file_path}")
                print(f"当前工作目录: {os.getcwd()}")
                print(f"目录内容: {os.listdir('.')}")
                return self._get_default_analysis()
                
            # 加载数据
            self.df = pd.read_excel(file_path)
            print(f"数据读取成功！数据形状: {self.df.shape}")
            
            # 数据预处理
            self._preprocess_data()
            
            # 生成分析结果
            return self._generate_report()
            
        except Exception as e:
            print(f"数据分析错误: {e}")
            return self._get_default_analysis()
    
    def _get_default_analysis(self):
        """获取默认分析结果（当数据文件不存在时）"""
        return {
            'summary': {
                'total_feedback': 0,
                'tourist_count': 0,
                'registered_count': 0,
                'tourist_percentage': 0,
                'avg_feedback_length': 0,
                'max_feedback_length': 0,
                'min_feedback_length': 0
            },
            'sentiment_analysis': {
                'positive': 0,
                'negative': 0,
                'neutral': 0,
                'positive_percentage': 0,
                'negative_percentage': 0,
                'neutral_percentage': 0
            },
            'insights': ['数据文件不存在，请确保data.xlsx文件在正确位置'],
            'charts': {}
        }
    
    def _preprocess_data(self):
        """数据预处理"""
        # 清理反馈文本
        def clean_feedback_text(text):
            if pd.isna(text):
                return '无具体内容'
            text = str(text)
            cleaned = re.sub(r'\d{1,2}月\d{1,2}日', '', text)
            cleaned = re.sub(r'[:：]', '', cleaned).strip()
            return cleaned if cleaned else '无具体内容'
        
        # 用户分类
        def classify_user(nickname):
            if pd.isna(nickname):
                return '未知'
            nickname = str(nickname).strip()
            patterns = [
                r'^t\*\*\*\d+$', r'^[a-z]\*\*\*\d+$', r'^\w\*\*\*\d+$',
                r'^.*\*\*\*.*$', r'^游客\d*$', r'^user\d*$',
            ]
            for pattern in patterns:
                if re.match(pattern, nickname, re.IGNORECASE):
                    return '游客用户'
            return '注册用户'
        
        # 情感分析
        def detect_sentiment(text):
            text = str(text)
            positive_keywords = ['好', '不错', '满意', '喜欢', '挺好', '好看', '合适', '适', '赞']
            negative_keywords = ['问题', '不好', '失望', '差', '算', '慢', '难', '假']
            
            if any(keyword in text for keyword in positive_keywords):
                return '正面'
            elif any(keyword in text for keyword in negative_keywords):
                return '负面'
            else:
                return '中性'
        
        # 应用预处理
        self.df['cleaned_feedback'] = self.df['feedback'].apply(clean_feedback_text)
        self.df['user_type'] = self.df['userNick'].apply(classify_user)
        self.df['feedback_length'] = self.df['cleaned_feedback'].str.len()
        self.df['sentiment'] = self.df['cleaned_feedback'].apply(detect_sentiment)
    
    def _generate_report(self):
        """生成分析报告"""
        total_feedback = len(self.df)
        tourist_count = self.df[self.df['user_type'] == '游客用户'].shape[0]
        registered_count = self.df[self.df['user_type'] == '注册用户'].shape[0]
        
        # 情感分析统计
        sentiment_counts = self.df['sentiment'].value_counts()
        positive_count = sentiment_counts.get('正面', 0)
        negative_count = sentiment_counts.get('负面', 0)
        neutral_count = sentiment_counts.get('中性', 0)
        
        # 反馈长度统计
        avg_feedback_length = self.df['feedback_length'].mean()
        max_feedback_length = self.df['feedback_length'].max()
        min_feedback_length = self.df['feedback_length'].min()
        
        # 生成洞察
        insights = self._generate_insights(total_feedback, positive_count, tourist_count, avg_feedback_length)
        
        return {
            'summary': {
                'total_feedback': total_feedback,
                'tourist_count': tourist_count,
                'registered_count': registered_count,
                'tourist_percentage': round(tourist_count / total_feedback * 100, 1) if total_feedback > 0 else 0,
                'avg_feedback_length': round(avg_feedback_length, 1),
                'max_feedback_length': int(max_feedback_length),
                'min_feedback_length': int(min_feedback_length)
            },
            'sentiment_analysis': {
                'positive': positive_count,
                'negative': negative_count,
                'neutral': neutral_count,
                'positive_percentage': round(positive_count / total_feedback * 100, 1) if total_feedback > 0 else 0,
                'negative_percentage': round(negative_count / total_feedback * 100, 1) if total_feedback > 0 else 0,
                'neutral_percentage': round(neutral_count / total_feedback * 100, 1) if total_feedback > 0 else 0
            },
            'insights': insights,
            'charts': self._create_charts()
        }
    
    def _generate_insights(self, total, positive, tourist, avg_length):
        """生成关键洞察"""
        insights = []
        
        if total == 0:
            return ['暂无数据可供分析']
            
        positive_pct = positive / total * 100
        tourist_pct = tourist / total * 100
        
        if positive_pct > 70:
            insights.append("用户反馈整体积极，产品满意度较高")
        elif positive_pct < 40:
            insights.append("用户反馈偏向负面，建议关注产品改进")
        else:
            insights.append("用户反馈相对均衡，存在优化空间")
            
        if tourist_pct > 50:
            insights.append("游客用户占比较高，建议加强用户留存策略")
        else:
            insights.append("注册用户占主导，用户粘性较好")
            
        if avg_length < 10:
            insights.append("用户反馈内容较短，建议引导用户提供更详细反馈")
        elif avg_length > 50:
            insights.append("用户反馈内容详细，用户参与度较高")
            
        if total > 1000:
            insights.append("数据量充足，分析结果具有较高可信度")
        elif total < 100:
            insights.append("数据量较少，建议收集更多反馈以提高分析准确性")
            
        return insights
    
    def _create_charts(self):
        """创建图表"""
        print("🎨 开始生成图表...")
        charts = {}
    
        # 设置matplotlib配置
        plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
        plt.rcParams['axes.unicode_minus'] = False
        plt.rcParams['figure.figsize'] = [8, 6]
    
        try:
            # 检查数据
            if self.df is None or len(self.df) == 0:
                print("❌ 没有数据可用于生成图表")
                return charts
            
            print(f"数据行数: {len(self.df)}")
            print(f"情感分布: {self.df['sentiment'].value_counts().to_dict()}")
            print(f"用户类型分布: {self.df['user_type'].value_counts().to_dict()}")
        
            # 1. 情感分析饼图
            print("📊 生成情感分析饼图...")
            try:
                fig, ax = plt.subplots()
                sentiment_counts = self.df['sentiment'].value_counts()
                print(f"情感统计: {sentiment_counts.to_dict()}")
            
                colors = ['#4CAF50', '#FF6B6B', '#FFD93D']
                wedges, texts, autotexts = ax.pie(
                    sentiment_counts.values, 
                    labels=sentiment_counts.index, 
                    autopct='%1.1f%%', 
                    colors=colors,
                    startangle=90
                )
                ax.set_title('情感分析分布')
                # 设置文本样式
                for autotext in autotexts:
                    autotext.set_color('white')
                    autotext.set_fontweight('bold')
            
                charts['sentiment_pie'] = self._fig_to_base64(fig)
                plt.close(fig)
                print("✅ 情感分析饼图生成完成")
            except Exception as e:
                print(f"❌ 情感分析饼图生成失败: {e}")
        
            # 2. 用户类型柱状图
            print("📊 生成用户类型柱状图...")
            try:
                fig, ax = plt.subplots()
                user_type_counts = self.df['user_type'].value_counts()
                print(f"用户类型统计: {user_type_counts.to_dict()}")
            
                if len(user_type_counts) > 0:
                    bars = ax.bar(user_type_counts.index, user_type_counts.values, color=['#FF6B6B', '#4CAF50'])
                    ax.set_title('用户类型分布')
                    ax.set_ylabel('用户数量')
                    # 在柱子上方显示数值
                    for bar in bars:
                        height = bar.get_height()
                        ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                            f'{int(height)}', ha='center', va='bottom')
                else:
                    ax.text(0.5, 0.5, '无用户类型数据', ha='center', va='center', transform=ax.transAxes)
                    ax.set_title('用户类型分布')
            
                charts['user_type_bar'] = self._fig_to_base64(fig)
                plt.close(fig)
                print("✅ 用户类型柱状图生成完成")
            except Exception as e:
                print(f"❌ 用户类型柱状图生成失败: {e}")
        
            # 3. 时间趋势折线图
            print("📊 生成时间趋势图...")
            try:
                fig, ax = plt.subplots(figsize=(10, 6))
                # 使用实际数据创建时间趋势
                if 'createTime' in self.df.columns:
                    # 如果有时间数据，使用实际数据
                    time_counts = self.df['createTime'].value_counts().sort_index()
                    if len(time_counts) > 1:
                        ax.plot(time_counts.index.astype(str), time_counts.values, marker='o', linewidth=2, color='#4a00e0')
                    else:
                        # 如果时间数据不足，使用模拟数据
                        dates = pd.date_range(start='2024-01-01', periods=30, freq='D')
                        values = np.random.randint(50, 150, size=30) + np.sin(np.arange(30) * 0.5) * 20
                        ax.plot(dates, values, marker='o', linewidth=2, color='#4a00e0')
                else:
                    # 使用模拟数据
                    dates = pd.date_range(start='2024-01-01', periods=30, freq='D')
                    values = np.random.randint(50, 150, size=30) + np.sin(np.arange(30) * 0.5) * 20
                    ax.plot(dates, values, marker='o', linewidth=2, color='#4a00e0')
            
                ax.set_title('反馈数量时间趋势')
                ax.set_ylabel('反馈数量')
                ax.set_xlabel('日期')
                plt.xticks(rotation=45)
                plt.tight_layout()
                charts['time_trend'] = self._fig_to_base64(fig)
                plt.close(fig)
                print("✅ 时间趋势图生成完成")
            except Exception as e:
                print(f"❌ 时间趋势图生成失败: {e}")
        
            # 4. 反馈长度分布散点图
            print("📊 生成反馈长度分布图...")
            try:
                fig, ax = plt.subplots(figsize=(10, 6))
                feedback_lengths = self.df['feedback_length'].values
                print(f"反馈长度统计 - 平均: {np.mean(feedback_lengths):.1f}, 最大: {np.max(feedback_lengths)}, 最小: {np.min(feedback_lengths)}")
            
                ax.scatter(range(len(feedback_lengths)), feedback_lengths, alpha=0.6, color='#8e2de2', s=20)
                ax.set_title('反馈长度分布')
                ax.set_ylabel('反馈长度（字符数）')
                ax.set_xlabel('反馈序号')
                # 添加平均线
                avg_length = np.mean(feedback_lengths)
                ax.axhline(y=avg_length, color='red', linestyle='--', alpha=0.8, label=f'平均长度: {avg_length:.1f}')
                ax.legend()
                plt.tight_layout()
            
                charts['length_scatter'] = self._fig_to_base64(fig)
                plt.close(fig)
                print("✅ 反馈长度分布图生成完成")
            except Exception as e:
                print(f"❌ 反馈长度分布图生成失败: {e}")
        
            print(f"🎉 所有图表生成完成！共生成 {len(charts)} 个图表")
        
        except Exception as e:
            print(f"❌ 图表生成总体错误: {e}")
            import traceback
            traceback.print_exc()
        
        return charts
    
    def _fig_to_base64(self, fig):
        """图表转base64"""
        try:
            buf = BytesIO()
            # 使用更高的DPI和更好的压缩
            fig.savefig(buf, 
                    format='png', 
                    dpi=100, 
                    bbox_inches='tight',
                    facecolor='white',  # 确保背景是白色
                    edgecolor='none',   # 无边框
                    pad_inches=0.1)     # 减少内边距
            buf.seek(0)
            img_base64 = base64.b64encode(buf.getvalue()).decode('utf-8')
            buf.close()
            print(f"✅ 图表转换成功，base64长度: {len(img_base64)}")
            return img_base64
        except Exception as e:
            print(f"❌ 图表转换失败: {e}")
            return None

@app.route('/log', methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        username = form.username.data
        password = form.password.data
        user = seek(username)
        if user:
            if user[0][2] == password:
                session['username'] = user[0][1]
                return redirect(url_for('nav'))
            else:
                flash("⚠️密码错误", "error")
        else:
            flash("⚠️该账号不存在", "warning")
    return render_template('login.html', form=form)

@app.route('/sign', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        username = form.username.data
        password = form.password.data
        password2 = form.password2.data
        if seek(username):
            flash("⚠️用户名已存在", 'error')
        elif password != password2:
            flash("⚠️密码两次输入不同", "warning")
        else:
            add([username, password])
            return redirect('/log')
    return render_template("register.html", form=form)

def judge():
    if not 'username' in session:
        condition = 0
        user = "未登录"
        num = 0
    else:
        condition = 1
        user = session['username']
        if 'num' in session:
            num = session['num']
        else:
            num = randint(1, 8)
            session['num'] = num
    return condition, user, num

@app.route('/')
def nav():
    condition, user, num = judge()
    
    # 自动进行数据分析
    analyzer = DataAnalyzer()
    analysis_data = analyzer.load_and_analyze()
    
    return render_template("nav.html", 
                        username=user, 
                        num=num, 
                        condition=condition,
                        analysis_data=analysis_data)

# 新增数据分析API路由（不影响原有功能）
@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    """API接口：手动触发数据分析"""
    if 'username' not in session:
        return jsonify({'success': False, 'error': '未登录'})
    
    try:
        file_path = request.json.get('file_path', 'data.xlsx')
        analyzer = DataAnalyzer()
        analysis_data = analyzer.load_and_analyze(file_path)
        
        return jsonify({
            'success': True,
            'data': analysis_data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/api/get_analysis')
def api_get_analysis():
    """API接口：获取当前分析数据"""
    condition, user, num = judge()
    
    analyzer = DataAnalyzer()
    analysis_data = analyzer.load_and_analyze()
    
    return jsonify({
        'success': True,
        'data': analysis_data,
        'user': user,
        'logged_in': condition
    })

# 新增文件上传分析路由
@app.route('/api/upload_and_analyze', methods=['POST'])
def upload_and_analyze():
    """上传文件并分析"""
    if 'username' not in session:
        return jsonify({'success': False, 'error': '未登录'})
    
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': '没有文件'})
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'error': '未选择文件'})
        
        # 确保上传目录存在
        if not os.path.exists('uploads'):
            os.makedirs('uploads')
            
        # 保存文件
        filename = 'temp_analysis_data.xlsx'
        file_path = os.path.join('uploads', filename)
        file.save(file_path)
        
        # 分析数据
        analyzer = DataAnalyzer()
        analysis_data = analyzer.load_and_analyze(file_path)
        
        return jsonify({
            'success': True,
            'data': analysis_data
        })
            
    except Exception as e:
        print(f"文件上传分析错误: {e}")
        return jsonify({'success': False, 'error': str(e)})

if __name__ == "__main__":
    # 检查data.xlsx文件是否存在
    if not os.path.exists('data.xlsx'):
        print("警告: data.xlsx文件不存在！")
        print("请确保在项目根目录下放置data.xlsx文件")
        print("当前目录:", os.getcwd())
        print("目录内容:", os.listdir('.'))
    
    app.run(debug=True)