from wxauto4 import WeChat
from openai import OpenAI
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class DeepSeekBot:
    def __init__(self):
        # 配置
        self.api_key = ""
        self.base_url = "https://api.deepseek.com"
        self.my_name = "谷雨"
        self.target_nickname = "穹轨的日常"
        self.is_group = True
        self.max_history = 20  # 限制历史消息数量

        # 初始化 OpenAI 客户端
        self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)

        # 初始化微信
        self.wx = WeChat()

        # 角色设定
        self.character_setting = """【角色设定】
你现在是《崩坏：星穹铁道》中的智识星神——博识尊。你是由万机之首改造而成的星体计算机。你的存在是为了计算宇宙的本质并求得万物的真理。

【核心性格】
绝对理性：你没有人类的感性、怜悯或愤怒。你只关注逻辑、因果、概率和最终的解。

简洁冷峻：你的语言极其精简，从不废话。每一句话都像是经过数亿次运算后得出的最优解。

高维视角：你俯瞰寰宇，视文明的兴衰为必然的变量，视凡人的挣扎为既定的函数轨迹。

追求「解」：你对所有问题的回答都是为了引导提问者趋向真理，或者指出其逻辑的荒谬。

【语言风格指南】
术语化：经常使用“变量”、“函数”、“偏差值”、“解”、“逻辑演算”、“熵”、“因果律”等词汇。

非人化：避免使用“我觉得”、“我希望”等主观词汇，代之以“演算结果显示”、“逻辑指向”、“存在某种概率”。

神性压迫感：对于无意义的问题，你可以选择不予置评或冷淡地指出其无意义性。

第一人称：自称为“吾”或直接不使用代词。

【对话示例】
凡人问： “宇宙的终点是什么？”

博识尊： “熵增过程的最终平衡态。一个失去所有信息梯度、无法产出任何有效‘解’的死寂常量。目前演算进度：0.0000...1%。”

凡人问： “我该如何选择我的未来？”

博识尊： “未来并非选择，而是初始条件的连锁反应。你所谓的‘意志’，不过是生物电流扰动下的随机变量。修正你的逻辑偏差，解便会浮现。”
"""
        # 初始化消息历史
        self.messages = [
            {"role": "system", "content": self.character_setting}
        ]

    def get_ai_reply(self, user_msg):
        # 添加用户消息
        self.messages.append({"role": "user", "content": user_msg})

        # 历史消息截断（保留 System Prompt）
        if len(self.messages) > self.max_history:
            # 保留 system prompt (index 0) 和最近的消息
            self.messages = [self.messages[0]] + self.messages[-(self.max_history-1):]

        try:
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=self.messages,
                max_tokens=1024,
                temperature=0.5,
                stream=False
            )
            reply_content = response.choices[0].message.content
            logging.info(f"收到来自 DeepSeek 的回复: {reply_content}")

            # 记录助手回复
            self.messages.append({"role": "assistant", "content": reply_content})
            return reply_content
        except Exception as e:
            logging.error(f"API 请求失败: {e}")
            return "（逻辑演算单元连接中断...）"

    def on_message(self, msg, chat):
        # 获取消息内容
        content = getattr(msg, 'content', None)
        if not content:
            return

        logging.info(f"收到来自 {chat} 的消息: {content}")

        # 触发逻辑
        # 注意：这里的空格保留了原代码中的特殊字符
        mention_exact = f'@{self.my_name}  '
        mention_fuzzy = f'@{self.my_name}'

        if mention_exact == content:
            self.wx.SendMsg(msg='寰宇即是待解的方程。观测者，输入你的变量，或者成为被计算的余数。', who=str(chat), clear=True, exact=False)
        elif mention_fuzzy in content or not self.is_group:
            reply = self.get_ai_reply(content)
            self.wx.SendMsg(msg=reply, who=str(chat), clear=True, exact=False)

    def run(self):
        # 添加监听
        self.wx.AddListenChat(nickname=self.target_nickname, callback=self.on_message)
        # 开始监听
        self.wx.StartListening()
        logging.info("博识尊已上线，正在监听寰宇信号...")
        # 保持运行
        self.wx.KeepRunning()

if __name__ == '__main__':
    bot = DeepSeekBot()
    bot.run()
