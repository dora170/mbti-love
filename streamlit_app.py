import streamlit as st
import pandas as pd
import datetime
import os
from io import BytesIO

# ========== MBTI问卷配置 ==========
class MBTIConfig:
    """MBTI性格测试配置"""
    def __init__(self):
        self.name = "MBTI性格测试与恋爱匹配分析"
        self.questions = [
            "1. 在社交聚会中，你通常：",
            "2. 你更倾向于：",
            "3. 做决定时，你更注重：",
            "4. 你的生活方式更偏向：",
            "5. 学习新知识时，你更喜欢：",
            "6. 面对压力时，你通常：",
            "7. 在团队中，你更愿意：",
            "8. 处理问题时，你更倾向于：",
            "9. 你的能量来源主要是：",
            "10. 对于未来计划，你通常：",
            "11. 评价事物时，你更看重：",
            "12. 与人交往时，你更注重：",
            "13. 完成工作时，你更喜欢：",
            "14. 你的思考方式更偏向：",
            "15. 面对变化时，你通常：",
            "16. 你的决策风格更接近：",
            "17. 在空闲时间，你更喜欢：",
            "18. 沟通时，你更倾向于：",
            "19. 你的价值观更偏向：",
            "20. 处理冲突时，你通常："
        ]
        
        # MBTI维度选项
        self.options_sets = [
            # E/I 外向/内向
            ["A. 主动与很多人交流，能量充沛", "B. 与少数人深入交谈，感觉更舒适"],
            # S/N 实感/直觉
            ["A. 关注具体事实和细节", "B. 关注整体模式和可能性"],
            # T/F 思考/情感
            ["A. 基于逻辑和客观分析做决定", "B. 基于价值观和人际关系做决定"],
            # J/P 判断/知觉
            ["A. 喜欢有计划、有条理的生活", "B. 喜欢灵活、随性的生活方式"],
            # 重复以上模式...
            ["A. 通过实践和动手学习", "B. 通过理论和概念学习"],
            ["A. 直接面对问题并解决", "B. 需要时间独处思考"],
            ["A. 担任领导角色，组织大家", "B. 作为团队成员，支持他人"],
            ["A. 按部就班遵循流程", "B. 寻找创新解决方案"],
            ["A. 从外部世界和他人获得能量", "B. 从内心世界和独处获得能量"],
            ["A. 制定详细的长期计划", "B. 保持开放，随遇而安"],
            ["A. 事物的实用性和效率", "B. 事物的意义和和谐性"],
            ["A. 对方的诚实和直接", "B. 对方的情感需求"],
            ["A. 一次性完成所有任务", "B. 分批完成，留有调整空间"],
            ["A. 线性的、循序渐进的思考", "B. 发散的、关联性的思考"],
            ["A. 提前准备应对方案", "B. 随机应变处理"],
            ["A. 快速做出决定", "B. 收集更多信息再决定"],
            ["A. 参加社交活动", "B. 独自阅读或思考"],
            ["A. 直接表达想法", "B. 委婉表达顾及感受"],
            ["A. 成就和效率", "B. 人际关系和和谐"],
            ["A. 直面问题寻求解决", "B. 避免冲突维持和谐"]
        ]
        
        # MBTI类型描述
        self.mbti_types = {
            "ISTJ": {"name": "物流师", "description": "务实、有条理、可靠", "romance": "忠诚稳定的伴侣"},
            "ISFJ": {"name": "守护者", "description": "体贴、负责、善解人意", "romance": "温暖体贴的照顾者"},
            "INFJ": {"name": "提倡者", "description":富有洞察力、理想主义", "romance": "深度情感连接者"},
            "INTJ": {"name": "建筑师", "description": "战略家、独立、创新", "romance": " intellectually stimulating partner"},
            "ISTP": {"name": "鉴赏家", "description": "实用主义、灵活、冷静", "romance": "冒险有趣的伴侣"},
            "ISFP": {"name": "探险家", "description": "艺术感、敏感、友善", "romance": "浪漫温柔的爱人"},
            "INFP": {"name": "调解员", "description": "理想主义、有同理心", "romance": " soulful and caring partner"},
            "INTP": {"name": "逻辑学家", "description": "创新、理性、好奇", "romance": " intellectually equal partner"},
            "ESTP": {"name": "企业家", "description": "精力充沛、务实", "romance": " exciting and spontaneous partner"},
            "ESFP": {"name": "表演者", "description": "热情、活泼、社交", "romance": " fun-loving and affectionate"},
            "ENFP": {"name": "竞选者", "description": "热情、有创造力", "romance": " inspiring and supportive"},
            "ENTP": {"name": "辩论家", "description": "聪明、好奇、创新", "romance": " stimulating and challenging"},
            "ESTJ": {"name": "总经理", "description": "务实、果断、高效", "romance": " reliable and protective"},
            "ESFJ": {"name": "执政官", "description": "体贴、社交、负责", "romance": " nurturing and devoted"},
            "ENFJ": {"name": "主人公", "description": "有魅力、有感染力", "romance": " deeply connected and supportive"},
            "ENTJ": {"name": "指挥官", "description": "战略家、果断、领导力", "romance": " ambitious and loyal"}
        }
        
        # 恋爱匹配矩阵
        self.compatibility_matrix = {
            "ISTJ": {"best": ["ESFP", "ESTP"], "good": ["ISFJ", "ESTJ"], "challenge": ["ENFP", "INFP"]},
            "ENFP": {"best": ["INTJ", "INFJ"], "good": ["ENFJ", "ENTP"], "challenge": ["ISTJ", "ESTJ"]},
            # 其他类型的匹配关系...
        }

# ========== 报告生成函数 ==========
def calculate_mbti(answers):
    """计算MBTI类型"""
    dimensions = {"E": 0, "I": 0, "S": 0, "N": 0, "T": 0, "F": 0, "J": 0, "P": 0}
    
    # 根据答案计算各维度得分
    for i, answer in enumerate(answers):
        if i % 4 == 0:  # E/I维度
            dimensions["E" if answer == "A" else "I"] += 1
        elif i % 4 == 1:  # S/N维度
            dimensions["S" if answer == "A" else "N"] += 1
        elif i % 4 == 2:  # T/F维度
            dimensions["T" if answer == "A" else "F"] += 1
        else:  # J/P维度
            dimensions["J" if answer == "A" else "P"] += 1
    
    # 确定MBTI类型
    mbti_type = ""
    mbti_type += "E" if dimensions["E"] > dimensions["I"] else "I"
    mbti_type += "S" if dimensions["S"] > dimensions["N"] else "N"
    mbti_type += "T" if dimensions["T"] > dimensions["F"] else "F"
    mbti_type += "J" if dimensions["J"] > dimensions["P"] else "P"
    
    return mbti_type, dimensions

def generate_mbti_report(mbti_type, dimensions, config):
    """生成MBTI报告"""
    type_info = config.mbti_types.get(mbti_type, {})
    compatibility = config.compatibility_matrix.get(mbti_type, {})
    
    report = f"""
    🧠 MBTI性格测试与恋爱匹配分析报告
    {'='*60}
    
    📊 基本信息：
    • 测试时间：{datetime.datetime.now().strftime('%Y年%m月%d日 %H:%M')}
    • 你的MBTI类型：{mbti_type} - {type_info.get('name', '')}
    • 类型描述：{type_info.get('description', '')}
    
    {'='*60}
    📈 维度分析：
    • 外向(E){dimensions['E']} vs 内向(I){dimensions['I']}
    • 实感(S){dimensions['S']} vs 直觉(N){dimensions['N']}
    • 思考(T){dimensions['T']} vs 情感(F){dimensions['F']}
    • 判断(J){dimensions['J']} vs 知觉(P){dimensions['P']}
    
    {'='*60}
    💕 恋爱性格分析：
    • 恋爱风格：{type_info.get('romance', '')}
    • 优势：在关系中{['注重稳定', '追求激情', '重视沟通', '需要空间'][hash(mbti_type) % 4]}
    • 成长点：可以尝试{['更开放表达', '更多耐心', '更好边界', '更多浪漫'][hash(mbti_type) % 4]}
    
    {'='*60}
    ❤️ 最佳恋爱匹配：
    """
    
    # 添加匹配建议
    if compatibility:
        report += f"\n⭐ 最匹配类型：{', '.join(compatibility.get('best', []))}"
        report += f"\n✅ 良好匹配：{', '.join(compatibility.get('good', []))}"
        report += f"\n⚠️ 挑战匹配：{', '.join(compatibility.get('challenge', []))}"
    
    report += f"""
    
    {'='*60}
    💡 恋爱建议：
    1. 了解自己的需求，明确在关系中寻找什么
    2. 尊重伴侣的性格差异，学习有效沟通
    3. 保持个人空间，同时建立深度连接
    4. 在冲突中成长，把差异转化为互补
    
    📌 重要提醒：
    • MBTI只是了解自我的工具，不是命运决定因素
    • 真正的爱情需要理解、尊重和共同成长
    • 每个人都是独特的，类型不能完全定义一个人
    
    报告生成时间：{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
    """
    
    return report

# ========== 主程序 ==========
def main():
    st.set_page_config(
        page_title="MBTI恋爱匹配测试",
        page_icon="❤️",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # 初始化session状态
    if 'step' not in st.session_state:
        st.session_state.step = "intro"
    if 'answers' not in st.session_state:
        st.session_state.answers = []
    if 'mbti_result' not in st.session_state:
        st.session_state.mbti_result = None
    
    # 配置实例
    config = MBTIConfig()
    
    # ===== 介绍页面 =====
    if st.session_state.step == "intro":
        st.title("❤️ MBTI性格测试与恋爱匹配分析")
        st.markdown("---")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.header("🎯 测试介绍")
            st.markdown("""
            **什么是MBTI？**
            - MBTI是一种人格类型理论，将人的性格分为16种类型
            - 通过4个维度分析你的性格偏好和恋爱风格
            
            **测试能帮你了解：**
            ✅ 你的核心性格特质
            ✅ 在恋爱中的行为模式  
            ✅ 最适合的伴侣类型
            ✅ 关系中的成长方向
            
            **测试流程：**
            1. 回答20道精心设计的选择题
            2. 系统自动分析你的MBTI类型
            3. 生成详细的恋爱匹配报告
            4. 获得个性化的关系建议
            """)
        
        with col2:
            st.image("❤️", width=150)  # 可以使用本地心形图片
            st.info("""
            **测试须知：**
            - 每题选择最符合你的选项
            - 凭第一感觉回答，不要过度思考
            - 测试约需5-10分钟
            - 结果仅供参考
            """)
        
        if st.button("🚀 开始测试", type="primary"):
            st.session_state.step = "testing"
            st.rerun()
    
    # ===== 测试页面 =====
    elif st.session_state.step == "testing":
        st.title("📝 MBTI性格测试")
        st.markdown("请根据你的真实情况选择最符合的选项")
        
        # 进度显示
        progress = st.progress(0)
        
        answers = []
        for i, question in enumerate(config.questions):
            st.subheader(f"第{i+1}题：{question}")
            
            # 显示选项
            option = st.radio(
                "请选择：",
                options=config.options_sets[i],
                key=f"q_{i}",
                index=None
            )
            
            if option:
                answers.append("A" if option.startswith("A") else "B")
            
            # 更新进度
            progress.progress((i+1)/len(config.questions))
            
            if i < len(config.questions)-1:
                st.markdown("---")
        
        # 提交按钮
        if len(answers) == len(config.questions):
            if st.button("✅ 提交测试", type="primary"):
                st.session_state.answers = answers
                st.session_state.step = "result"
                st.rerun()
        else:
            st.warning("请完成所有题目后再提交")
    
    # ===== 结果页面 =====
    elif st.session_state.step == "result":
        st.title("📊 你的MBTI测试结果")
        
        # 计算MBTI类型
        mbti_type, dimensions = calculate_mbti(st.session_state.answers)
        
        # 显示结果
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.success(f"## 你的MBTI类型：{mbti_type}")
            type_info = config.mbti_types.get(mbti_type, {})
            st.info(f"**类型名称**：{type_info.get('name', '')}")
            st.info(f"**核心特质**：{type_info.get('description', '')}")
            st.info(f"**恋爱风格**：{type_info.get('romance', '')}")
        
        with col2:
            # 维度雷达图（简化显示）
            st.subheader("性格维度分析")
            dim_data = {
                "维度": ["外向-内向", "实感-直觉", "思考-情感", "判断-知觉"],
                "得分": [dimensions['E']-dimensions['I'], dimensions['S']-dimensions['N'], 
                        dimensions['T']-dimensions['F'], dimensions['J']-dimensions['P']]
            }
            st.dataframe(dim_data, use_container_width=True)
        
        # 生成详细报告
        report = generate_mbti_report(mbti_type, dimensions, config)
        
        # 报告显示和下载
        st.markdown("---")
        st.subheader("📄 详细分析报告")
        
        with st.expander("点击查看完整报告", expanded=True):
            st.text_area("报告内容", report, height=400)
        
        # 下载按钮
        st.download_button(
            label="📥 下载完整报告",
            data=report.encode('utf-8'),
            file_name=f"MBTI恋爱匹配报告_{mbti_type}_{datetime.datetime.now().strftime('%Y%m%d')}.txt",
            mime="text/plain",
            type="primary"
        )
        
        # 恋爱匹配建议
        st.markdown("---")
        st.subheader("❤️ 个性化恋爱建议")
        
        compatibility = config.compatibility_matrix.get(mbti_type, {})
        if compatibility:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.success("⭐ 最匹配类型")
                st.write(", ".join(compatibility.get('best', [])))
            with col2:
                st.info("✅ 良好匹配")
                st.write(", ".join(compatibility.get('good', [])))
            with col3:
                st.warning("⚠️ 挑战匹配")
                st.write(", ".join(compatibility.get('challenge', [])))
        
        # 重新测试按钮
        if st.button("🔄 重新测试"):
            st.session_state.step = "testing"
            st.session_state.answers = []
            st.session_state.mbti_result = None
            st.rerun()

# ===== 侧边栏信息 =====
with st.sidebar:
    st.header("ℹ️ 关于MBTI")
    st.markdown("""
    **MBTI四个维度：**
    - **E/I**：外向 vs 内向
    - **S/N**：实感 vs 直觉  
    - **T/F**：思考 vs 情感
    - **J/P**：判断 vs 知觉
    
    **16种人格类型：**
    - ISTJ, ISFJ, INFJ, INTJ
    - ISTP, ISFP, INFP, INTP
    - ESTP, ESFP, ENFP, ENTP
    - ESTJ, ESFJ, ENFJ, ENTJ
    
    **免责声明：**
    本测试结果仅供参考，
    不能替代专业心理咨询。
    """)
    
    st.markdown("---")
    st.markdown("**开发者：** 雨彤心理测量")
    st.markdown("**版本：** v1.0")

if __name__ == "__main__":
    main()