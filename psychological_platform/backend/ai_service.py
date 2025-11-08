"""
AI服务模块 - 用于生成AI回复和数据总结
基于ModelScope的MiniMax模型
"""
from openai import OpenAI
import os
import logging
from typing import Optional

# 配置日志
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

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

请根据学生的倾诉内容，**用中文**生成一段温暖、鼓励、实用的回复。要求：
1. 语气温和、亲切，像朋友一样
2. 理解学生的感受，给予共情
3. 提供具体、可操作的建议
4. 字数控制在150-200字左右
5. 使用"你"而不是"您"，更亲切
6. 可以适当使用"～"、"呀"等语气词，让回复更温暖
"""
        
        # 记录请求信息
        logger.info("=" * 80)
        logger.info(f"【AI回复生成请求】")
        logger.info(f"情绪类型: {emotion_type}")
        logger.info(f"学生倾诉内容: {student_content}")
        logger.info(f"系统提示词: {system_prompt}")
        logger.info(f"用户提示词: {user_prompt}")
        logger.info("=" * 80)
        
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
            
            # 记录AI原始回复（完整内容）
            logger.info("-" * 80)
            logger.info(f"【AI原始回复（清理前）】")
            logger.info(f"长度: {len(ai_reply)} 字符")
            logger.info(f"完整内容:\n{ai_reply}")
            logger.info("-" * 80)
            
            # 如果回复为空，直接返回
            if not ai_reply:
                logger.warning("警告：AI返回的回复为空")
                return None
            
            # 清理AI回复：移除可能的思考过程标记
            import re
            
            # 移除XML标签和思考过程（包括redacted_reasoning）
            original_length = len(ai_reply)
            ai_reply_cleaned = re.sub(r'<think>.*?</think>', '', ai_reply, flags=re.DOTALL | re.IGNORECASE)
            ai_reply = ai_reply_cleaned.strip()
            
            # 记录清理后的回复（完整内容）
            logger.info("-" * 80)
            logger.info(f"【AI清理后回复】")
            logger.info(f"原始长度: {original_length} 字符")
            logger.info(f"清理后长度: {len(ai_reply)} 字符")
            logger.info(f"完整内容:\n{ai_reply}")
            logger.info("-" * 80)
            
            # 如果清理后为空，返回None
            if not ai_reply:
                logger.warning("警告：清理后回复为空")
                return None
            
            logger.info(f"【最终返回的AI回复】长度: {len(ai_reply)} 字符")
            logger.info("=" * 80)
            
            return ai_reply
        except Exception as e:
            logger.error(f"AI回复生成失败: {e}", exc_info=True)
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
        # 记录请求信息
        logger.info("=" * 80)
        logger.info(f"【数据总结生成请求】")
        logger.info(f"数据类型: {data_type}")
        logger.info(f"数据内容: {data}")
        logger.info("=" * 80)
        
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
                logger.warning(f"不支持的数据类型: {data_type}")
                return None
            
            logger.info(f"提示词: {prompt}")
            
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
            
            # 记录生成的总结（完整内容）
            logger.info("-" * 80)
            logger.info(f"【生成的数据总结】")
            logger.info(f"长度: {len(summary)} 字符")
            logger.info(f"完整内容:\n{summary}")
            logger.info("-" * 80)
            logger.info("=" * 80)
            
            return summary
        except Exception as e:
            logger.error(f"数据总结生成失败: {e}", exc_info=True)
            return None

# 全局AI服务实例
ai_service = AIService()

