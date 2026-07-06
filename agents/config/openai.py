API_KEY='sk-d602249e4f9d4ae4bd3a8adb69ea064f'
BASE_URL='https://dashscope.aliyuncs.com/compatible-mode/v1'
# 文本模型（query_expansion / plot_agent 等纯文本调用）
model_name='qwen3.6-plus'
# 视觉模型（visual_refine_agent 的 completion_for_4v）
# 注意：DashScope 模型名小写，大写 Qwen3.5-Flash 会 404
vision_model_name='qwen3.6-plus'
temperature=0
# Qwen3 系列默认开启思考模式，会产出大量 reasoning token，既慢又会吃掉 max_tokens 预算
# 导致正式回答被截断/为空。这里默认关闭；如需开启改 True 即可。
enable_thinking=False
