import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'SimSun', 'KaiTi', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

def generate_virtual_data():
    classes = ['高一(1)班', '高一(2)班', '高一(3)班']
    num_students_per_class = [18, 17, 15]
    names = [
        '张伟', '李娜', '王芳', '刘洋', '陈明', '杨静', '赵强', '黄丽',
        '周杰', '吴敏', '徐磊', '孙燕', '马超', '朱婷', '胡军', '郭靖',
        '林峰', '何雪', '高翔', '罗琳', '郑涛', '梁颖', '谢晨', '宋丹',
        '唐欣', '韩冰', '曹阳', '邓萍', '冯晨', '程琳', '蔡明', '彭勇',
        '潘婷', '袁野', '蒋梦', '沈浩', '于洋', '叶青', '卢晨', '崔莹',
        '任帅', '姜华', '廖莎', '田甜', '董浩', '吴江', '夏雨', '万芳'
    ]
    
    data = []
    student_idx = 0
    for class_idx, class_name in enumerate(classes):
        for i in range(num_students_per_class[class_idx]):
            name = names[student_idx % len(names)]
            if student_idx >= len(names):
                name = name + str(student_idx // len(names) + 1)
            
            np.random.seed(student_idx + class_idx * 10)
            chinese = np.random.randint(40, 101)
            math = np.random.randint(35, 101)
            english = np.random.randint(45, 101)
            total = chinese + math + english
            
            data.append({
                '班级': class_name,
                '学生姓名': name,
                '语文': chinese,
                '数学': math,
                '英语': english,
                '总分': total
            })
            student_idx += 1
    
    return pd.DataFrame(data)

def calculate_statistics(df, subject):
    scores = df[subject]
    mean_score = scores.mean()
    max_score = scores.max()
    min_score = scores.min()
    pass_rate = (scores >= 60).sum() / len(scores) * 100
    
    return {
        '平均分': round(mean_score, 1),
        '最高分': max_score,
        '最低分': min_score,
        '及格率': round(pass_rate, 1)
    }

def plot_histogram(df, subject):
    scores = df[subject]
    
    fig, ax = plt.subplots(figsize=(10, 6))
    n, bins, patches = ax.hist(scores, bins=10, edgecolor='black', alpha=0.7, color='#3498db')
    
    ax.set_xlabel('分数', fontsize=12)
    ax.set_ylabel('学生人数', fontsize=12)
    ax.set_title(f'{subject}成绩分布直方图', fontsize=14, fontweight='bold')
    ax.grid(axis='y', alpha=0.3)
    ax.set_xlim(0, 100)
    
    for i, patch in enumerate(patches):
        height = patch.get_height()
        if height > 0:
            ax.text(
                patch.get_x() + patch.get_width() / 2,
                height,
                f'{int(height)}人',
                ha='center',
                va='bottom',
                fontsize=10
            )
    
    plt.tight_layout()
    return fig

def main():
    st.set_page_config(
        page_title='学生成绩数据分析看板',
        page_icon='📊',
        layout='wide'
    )
    
    st.title('📊 学生成绩数据分析看板')
    st.markdown('---')
    
    df = generate_virtual_data()
    
    st.sidebar.header('🔍 筛选条件')
    
    all_classes = ['全部班级'] + sorted(df['班级'].unique().tolist())
    selected_class = st.sidebar.selectbox('选择班级', all_classes)
    
    subjects = ['语文', '数学', '英语']
    selected_subject = st.sidebar.selectbox('选择考试科目', subjects)
    
    if selected_class == '全部班级':
        filtered_df = df
    else:
        filtered_df = df[df['班级'] == selected_class]
    
    st.sidebar.markdown('---')
    st.sidebar.info(f'当前筛选: {selected_class} | {selected_subject}')
    st.sidebar.info(f'学生人数: {len(filtered_df)} 人')
    
    stats = calculate_statistics(filtered_df, selected_subject)
    
    st.subheader('📈 核心统计数据')
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric('平均分', f"{stats['平均分']} 分", delta=None)
    
    with col2:
        st.metric('最高分', f"{stats['最高分']} 分", delta=None)
    
    with col3:
        st.metric('最低分', f"{stats['最低分']} 分", delta=None)
    
    with col4:
        pass_rate_color = 'normal'
        if stats['及格率'] >= 80:
            pass_rate_color = 'normal'
        elif stats['及格率'] >= 60:
            pass_rate_color = 'off'
        else:
            pass_rate_color = 'inverse'
        st.metric('及格率', f"{stats['及格率']} %", delta=None)
    
    st.markdown('---')
    
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.subheader(f'📉 {selected_subject}成绩分布直方图')
        fig = plot_histogram(filtered_df, selected_subject)
        st.pyplot(fig)
    
    with col_right:
        st.subheader('🏆 总分TOP10排名')
        top10_df = filtered_df.nlargest(10, '总分')[['班级', '学生姓名', '总分', '语文', '数学', '英语']].reset_index(drop=True)
        top10_df.index = top10_df.index + 1
        top10_df.index.name = '排名'
        st.dataframe(top10_df, use_container_width=True)
    
    st.markdown('---')
    
    st.subheader('📋 详细成绩表')
    
    display_df = filtered_df[['班级', '学生姓名', '语文', '数学', '英语', '总分']].reset_index(drop=True)
    display_df.index = display_df.index + 1
    display_df.index.name = '序号'
    
    def highlight_pass(val):
        if isinstance(val, (int, float)):
            if val >= 60:
                return 'background-color: #d4edda; color: #155724'
            else:
                return 'background-color: #f8d7da; color: #721c24'
        return ''
    
    styled_df = display_df.style.applymap(highlight_pass, subset=['语文', '数学', '英语', '总分'])
    
    st.dataframe(styled_df, use_container_width=True)
    
    st.markdown('---')
    st.caption('数据说明：本看板展示虚拟学生成绩数据，用于数据分析演示。及格线为60分。')

if __name__ == '__main__':
    main()