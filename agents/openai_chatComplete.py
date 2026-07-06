import logging
import openai
from agents.config.openai import API_KEY, BASE_URL, model_name, vision_model_name, temperature, enable_thinking
from tenacity import (
    retry,
    stop_after_attempt,
    wait_random_exponential, stop_after_delay,
)
from models.model_config import MODEL_CONFIG


def print_chat_message(messages):
    for message in messages:
        logging.info(f"{message['role']}: {message['content']}")

@retry(wait=wait_random_exponential(min=0.02, max=1), stop=(stop_after_delay(10) | stop_after_attempt(100)))
def completion_with_backoff(messages):
    if model_name in MODEL_CONFIG.keys():

        port = MODEL_CONFIG[model_name]['port']
        model_full_path= MODEL_CONFIG[model_name]['model']
        
        openai_api_key = "EMPTY"
        openai_api_base = f"http://localhost:{port}/v1"

        client = openai.OpenAI(

            api_key=openai_api_key,
            base_url=openai_api_base,
        )
        try:
            response = client.chat.completions.create(

                model=model_full_path,
                messages=messages,
                temperature=temperature,
                timeout=30*60,
                max_tokens=4096,
                
            )
            result = response.choices[0].message
            answer = result.content
            return answer
        except KeyError:

            return None
        except openai.BadRequestError as e:

            return e

            

    else:
        client = openai.OpenAI(
            api_key=API_KEY,
            base_url=BASE_URL,
        )

        try:
            response = client.chat.completions.create(
            model=model_name,
            messages=messages,
            temperature=temperature,
            extra_body={'enable_thinking': enable_thinking},
        )
            result = response.choices[0].message
            answer = result.content
            return answer
        except KeyError:

            return None
        except openai.BadRequestError as e:
            return e


def completion_with_log(messages, enable_log=False):
    if enable_log:
        logging.info('========CHAT HISTORY========')
        print_chat_message(messages)
    response = completion_with_backoff(messages)
    if enable_log:
        logging.info('========RESPONSE========')
        logging.info(response)
        logging.info('========RESPONSE END========')
    return response


def completion_for_4v(messages):
    client = openai.OpenAI(
        api_key=API_KEY,
        base_url=BASE_URL,
    )

    response = client.chat.completions.create(

        model=vision_model_name,
        messages=messages,
        temperature=temperature,
        max_tokens=1000,
        extra_body={'enable_thinking': enable_thinking},
    )

    result = response.choices[0].message
    answer = result.content
    return answer
