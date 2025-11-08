"""
AI服务模块 - 用于生成AI回复和数据总结
基于ModelScope的MiniMax模型
"""
from openai import OpenAI
import os
from typing import Optional

class AIService:
    """AI服务类，用于生成心理辅导回复和数据总结"""
    
    def __init__(self):
        """初始化AI客户端"""
        self.client = OpenAI(
            base_url='https://api-inference.modelscope.cn/v1',
            api_key=os.getenv('MODELSCOPE_API_KEY', 'ms-eb4207b7-b200-43d9-bce2-a49c0b7b43b1')
        )
        self.model = 'MiniMax/MiniMax-M2'
    
    def generate_ai_reply(self, emotion_type: str, student_content: str) -> Optional[str]:
        """
        根据情绪类型和学生倾诉内容生成AI回复
        
        Args:
            emotion_type: 情绪类型（学业压力、人际矛盾、情绪低落、家庭困扰、自我认同）
            student_content: 学生倾诉的内容
            
        Returns:
            AI生成的回复内容，如果失败返回None
        """
        # 根据情绪类型设置不同的系统提示词
        emotion_prompts = {
            '学业压力': '你是一位温暖的心理辅导老师，擅长帮助学生缓解学业压力。回复要温和、鼓励，提供实用的学习方法建议。',
            '人际矛盾': '你是一位温暖的心理辅导老师，擅长帮助学生处理人际关系问题。回复要理解、包容，提供沟通技巧建议。',
            '情绪低落': '你是一位温暖的心理辅导老师，擅长帮助学生调节情绪。回复要共情、支持，提供情绪管理方法。',
            '家庭困扰': '你是一位温暖的心理辅导老师，擅长帮助学生处理家庭关系问题。回复要理解、尊重，提供家庭沟通建议。',
            '自我认同': '你是一位温暖的心理辅导老师，擅长帮助学生建立自信和自我认同。回复要肯定、鼓励，帮助学生发现自己的价值。'
        }
        
        system_prompt = emotion_prompts.get(emotion_type, '你是一位温暖的心理辅导老师，帮助学生解决心理困扰。')
        
        user_prompt = f"""学生倾诉的内容：
{student_content}

请根据学生的倾诉内容，生成一段温暖、鼓励、实用的回复。要求：
1. 语气温和、亲切，像朋友一样
2. 理解学生的感受，给予共情
3. 提供具体、可操作的建议
4. 字数控制在150-200字左右
5. 使用"你"而不是"您"，更亲切
6. 可以适当使用"～"、"呀"等语气词，让回复更温暖

请直接回复内容，不要添加任何前缀或说明。"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {'role': 'system', 'content': system_prompt},
                    {'role': 'user', 'content': user_prompt}
                ],
                stream=False,
                temperature=0.7,  # 适中的创造性
                max_tokens=500
            )
            
            ai_reply = response.choices[0].message.content.strip()
            return ai_reply
        except Exception as e:
            print(f"AI回复生成失败: {e}")
            return None
    
    def generate_summary(self, data_type: str, data: dict) -> Optional[str]:
        """
        生成数据总结
        
        Args:
            data_type: 数据类型（top_questions, weekly_stats, student_stats等）
            data: 数据字典
            
        Returns:
            生成的总结文本，如果失败返回None
        """
        try:
            if data_type == 'top_questions':
                # 高频问题总结
                prompt = f"""根据以下数据，生成一段简洁的心理课主题建议总结（50字以内）：

高频问题统计：
{data}

请总结出最需要关注的心理课主题，直接给出建议，不要添加前缀。"""
            elif data_type == 'weekly_stats':
                # 周统计总结
                prompt = f"""根据以下周统计数据，生成一段简洁的趋势分析（50字以内）：

周统计：{data}

请分析趋势，直接给出结论，不要添加前缀。"""
            else:
                return None
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {'role': 'system', 'content': '你是一位数据分析专家，擅长从数据中提取关键洞察。'},
                    {'role': 'user', 'content': prompt}
                ],
                stream=False,
                temperature=0.5,  # 较低创造性，更准确
                max_tokens=200
            )
            
            summary = response.choices[0].message.content.strip()
            return summary
        except Exception as e:
            print(f"数据总结生成失败: {e}")
            return None

# 全局AI服务实例
ai_service = AIService()

