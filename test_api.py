import openai
from agents.config.openai import API_KEY, BASE_URL, temperature


def test_api(model_name='qwen3.6-plus', prompt='你好，请用一句话介绍一下你自己。'):
    """测试 qwen 模型 API 是否可用。

    Args:
        model_name: 要测试的模型名称，默认 qwen3.6-plus。
        prompt: 发送给模型的测试内容。

    Returns:
        模型返回的文本回答；若调用失败返回 None。
    """
    client = openai.OpenAI(
        api_key=API_KEY,
        base_url=BASE_URL,
    )

    messages = [
        {'role': 'user', 'content': prompt},
    ]

    print(f'测试模型: {model_name}')
    print(f'BASE_URL: {BASE_URL}')
    print(f'请求内容: {prompt}')

    try:
        response = client.chat.completions.create(
            model=model_name,
            messages=messages,
            temperature=temperature,
        )
        answer = response.choices[0].message.content
        print(f'返回内容: {answer}')
        print('测试通过 ✓')
        return answer
    except Exception as e:
        print(f'调用失败: {type(e).__name__}: {e}')
        print('测试失败 ✗')
        return None


if __name__ == '__main__':
    # 包含 qwen3.6-plus 的模型测试列表，可按需增删
    test_models = [
        'qwen3.6-plus',
    ]

    for m in test_models:
        test_api(model_name=m)
        print('-' * 60)
