"""
AI服务模块 - 用于生成AI回复和数据总结
基于ModelScope的DeepSeek-R1模型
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
        """初始化AI客户端。未配置 MODELSCOPE_API_KEY 时仍可启动应用，但 AI 功能不可用。"""
        self.api_key = os.getenv('MODELSCOPE_API_KEY', '').strip()
        self.model = os.getenv('MODELSCOPE_MODEL', 'deepseek-ai/DeepSeek-R1-0528')
        self.client = None
        if not self.api_key:
            logger.warning("未设置 MODELSCOPE_API_KEY，AI 回复与数据总结将不可用")
            return
        self.client = OpenAI(
            base_url=os.getenv('MODELSCOPE_BASE_URL', 'https://api-inference.modelscope.cn/v1'),
            api_key=self.api_key
        )

    def _ensure_client(self) -> bool:
        if self.client is None:
            logger.warning("AI 客户端未初始化，请在 backend/.env 中设置 MODELSCOPE_API_KEY")
            return False
        return True
    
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
            '自我认同': '你是一位温暖的心理辅导老师，擅长帮助学生建立自信和自我认同。回复要肯定、鼓励，帮助学生发现自己的价值。',
            '其他': '你是一位温暖的心理辅导老师，善于在信息不完整时也能提供支持。回复要耐心、开放，帮助学生澄清需求并给予普适的关怀建议。'
        }
        
        if not self._ensure_client():
            return None

        system_prompt = emotion_prompts.get(emotion_type, '你是一位温暖的心理辅导老师，帮助学生解决心理困扰。')
        
        user_prompt = f"""学生倾诉的内容：
{student_content}

请根据学生的倾诉内容，**用中文**生成一段温暖、鼓励、实用的回复。要求：
1. 语气温和、亲切，像朋友一样
2. 理解学生的感受，给予共情
3. 提供具体、可操作的建议！一定不要太空泛，要具体到某个问题。
4. 字数不用太多。
5. 使用"你"而不是"您"，更亲切
6. 可以适当使用"～"、"呀"等语气词，让回复更温暖
"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {'role': 'system', 'content': system_prompt},
                    {'role': 'user', 'content': user_prompt}
                ],
                stream=False,
                temperature=0.7,  # 适中的创造性
                max_tokens=2048
            )
            
            ai_reply = response.choices[0].message.content.strip()
            
            # 记录AI回复
            logger.info("-" * 80)
            logger.info(f"【AI回复】")
            logger.info(f"长度: {len(ai_reply)} 字符")
            logger.info(f"完整内容:\n{ai_reply}")
            logger.info("-" * 80)
            
            # 如果回复为空，直接返回
            if not ai_reply:
                logger.warning("警告：AI返回的回复为空")
                return None
            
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

        if not self._ensure_client():
            return None
        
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
    
    def generate_weekly_summary_with_suggestions(self, questions_data: list) -> Optional[dict]:
        """
        生成本周心理问题总结报告，包含三条心理课主题建议
        
        Args:
            questions_data: 本周问题列表，每个问题包含 category_name, content 等字段
            
        Returns:
            包含 'summary' 和 'suggestions' 的字典，如果失败返回None
            suggestions 是包含三条建议的列表
        """
        logger.info("=" * 80)
        logger.info(f"【本周总结报告生成请求】")
        logger.info(f"问题数量: {len(questions_data)}")
        logger.info("=" * 80)

        if not self._ensure_client():
            return None
        
        try:
            # 统计各类别问题数量
            category_counts = {}
            category_examples = {}
            for q in questions_data:
                category = q.get('category_name', '其他')
                if category not in category_counts:
                    category_counts[category] = 0
                    category_examples[category] = []
                category_counts[category] += 1
                if len(category_examples[category]) < 2 and q.get('content'):
                    category_examples[category].append(q.get('content', '')[:100])  # 只取前100字作为示例
            
            # 构建问题统计文本，包含问题、AI预回答、老师回复
            stats_text = "本周学生心理问题统计（包含问题内容、AI预回答、老师回复）：\n\n"
            for i, q in enumerate(questions_data, 1):
                category = q.get('category_name', '其他')
                content = q.get('content', '无内容')
                ai_reply = q.get('ai_reply', '暂无AI预回答')
                teacher_replies = q.get('teacher_replies', [])
                
                stats_text += f"问题{i}（{category}）：\n"
                stats_text += f"  学生问题：{content[:200]}{'...' if len(content) > 200 else ''}\n"
                stats_text += f"  AI预回答：{ai_reply[:200]}{'...' if len(ai_reply) > 200 else ''}\n"
                if teacher_replies:
                    for j, reply in enumerate(teacher_replies, 1):
                        stats_text += f"  老师回复{j}：{reply[:200]}{'...' if len(reply) > 200 else ''}\n"
                else:
                    stats_text += f"  老师回复：暂无\n"
                stats_text += "\n"
            
            # 添加类别统计
            stats_text += "\n类别统计：\n"
            for category, count in sorted(category_counts.items(), key=lambda x: x[1], reverse=True):
                stats_text += f"- {category}: {count}次\n"
            
            system_prompt = """你是一位专业的心理健康教育专家，擅长分析学生心理问题数据并给出教学建议。
你需要根据本周学生心理问题的统计数据，生成一份总结报告，并在最后严格按照指定格式输出三条心理课主题建议。"""
            
            user_prompt = f"""{stats_text}

请根据以上数据，生成一份本周学生心理问题总结报告。报告字数在200-300字，行文必须连贯。报告应包括：
1. 对本周学生心理问题的整体分分析
2. 主要问题类型的深入分析
3. 问题趋势和特点总结

**重要：在报告的最后，必须严格按照以下格式输出三条心理课主题建议：**

【心理课主题建议】
1. [第一条建议]
2. [第二条建议]
3. [第三条建议]

注意：
- 建议必须具体、可操作，针对本周出现的主要问题类型
- 建议格式必须严格遵循上述格式，每条建议前必须有数字编号和点号
- 建议内容要简洁明了，适合作为心理课主题，每条建议在10-15字。
- 建议不要太空泛，要具体到某个问题，不要出现三条建议字数相同的空泛回答。
反例：1.学业压力时间管理技巧
2.人际冲突解决沟通训练
3.情绪低落自我调节方法
优秀案例（参考格式和文风，不要完全照抄）：
1. 克服考试时的畏难情绪和慌乱
2. 把舍友相处成铁哥们的秘籍
3. 准确识别坏情绪淹没背后的身体信号
"""
            
            logger.info(f"提示词: {user_prompt[:500]}...")
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {'role': 'system', 'content': system_prompt},
                    {'role': 'user', 'content': user_prompt}
                ],
                stream=False,
                temperature=0.7,
                max_tokens=2048
            )
            
            full_content = response.choices[0].message.content.strip()
            
            logger.info("-" * 80)
            logger.info(f"【AI生成的完整内容】")
            logger.info(f"长度: {len(full_content)} 字符")
            logger.info(f"完整内容:\n{full_content}")
            logger.info("-" * 80)
            
            # 解析建议部分
            import re
            suggestions = []
            
            # 尝试匹配【心理课主题建议】部分
            suggestion_pattern = r'【心理课主题建议】\s*\n((?:\d+\.\s*[^\n]+\n?){3})'
            match = re.search(suggestion_pattern, full_content, re.MULTILINE)
            
            if match:
                suggestions_text = match.group(1)
                # 提取三条建议
                suggestion_items = re.findall(r'\d+\.\s*([^\n]+)', suggestions_text)
                suggestions = [item.strip() for item in suggestion_items[:3]]
            else:
                # 如果没有找到标准格式，尝试匹配数字编号的建议
                suggestion_items = re.findall(r'(?:^|\n)\s*\d+\.\s*([^\n]{10,20})', full_content, re.MULTILINE)
                suggestions = [item.strip() for item in suggestion_items[:3]]
            
            # 如果还是没找到，尝试从最后几行提取
            if len(suggestions) < 3:
                lines = full_content.split('\n')
                for line in reversed(lines[-10:]):  # 检查最后10行
                    match = re.match(r'^\s*\d+\.\s*(.+)', line.strip())
                    if match:
                        suggestions.insert(0, match.group(1).strip())
                        if len(suggestions) >= 3:
                            break
                suggestions = suggestions[:3]
            
            # 如果仍然不足3条，使用默认建议
            if len(suggestions) < 3:
                logger.warning(f"未能提取到足够的建议，已提取: {suggestions}")
                # 根据问题类型生成默认建议
                top_categories = sorted(category_counts.items(), key=lambda x: x[1], reverse=True)[:3]
                default_suggestions_map = {
                    '学业压力': '学业压力管理方法',
                    '人际矛盾': '人际沟通与冲突调节',
                    '情绪低落': '情绪管理与自我调节',
                    '家庭困扰': '家庭沟通与情感支持',
                    '自我认同': '自我认同与价值感建立',
                    '其他': '心理健康基础知识'
                }
                for i, (cat, _) in enumerate(top_categories):
                    if len(suggestions) < 3:
                        suggestions.append(default_suggestions_map.get(cat, '心理健康主题'))
            
            # 分离总结报告和建议部分
            summary = full_content
            if match:
                # 移除建议部分，只保留总结报告
                summary = full_content[:match.start()].strip()
            
            result = {
                'summary': summary,
                'suggestions': suggestions[:3]  # 确保只有3条
            }
            
            logger.info("-" * 80)
            logger.info(f"【解析结果】")
            logger.info(f"总结报告长度: {len(result['summary'])} 字符")
            logger.info(f"建议数量: {len(result['suggestions'])}")
            logger.info(f"建议内容: {result['suggestions']}")
            logger.info("=" * 80)
            
            return result
        except Exception as e:
            logger.error(f"本周总结报告生成失败: {e}", exc_info=True)
            return None

# 全局AI服务实例
ai_service = AIService()

