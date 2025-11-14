"""
Author: Joon Sung Park (joonspk@stanford.edu)

File: gpt_structure.py
Description: Wrapper functions for calling OpenAI APIs.
"""
import json
import random
import openai
import time
import dashscope

from utils import *

openai.api_key = openai_api_key
openai.api_base = openai_api_base
openai_model = model

def temp_sleep(seconds=0.1):
  time.sleep(seconds)

def ChatGPT_single_request(prompt): 
  temp_sleep()

  completion = openai.ChatCompletion.create(
    model="gpt-3.5-turbo", 
    messages=[{"role": "user", "content": prompt}]
  )
  return completion["choices"][0]["message"]["content"]


# ============================================================================
# #####################[SECTION 1: CHATGPT-3 STRUCTURE] ######################
# ============================================================================

def GPT4_request(prompt): 
  """
  Given a prompt and a dictionary of GPT parameters, make a request to OpenAI
  server and returns the response. 
  ARGS:
    prompt: a str prompt
    gpt_parameter: a python dictionary with the keys indicating the names of  
                   the parameter and the values indicating the parameter 
                   values.   
  RETURNS: 
    a str of GPT-3's response. 
  """
  temp_sleep()

  try: 
    completion = openai.ChatCompletion.create(
    model=model,
    messages=[{"role": "user", "content": prompt}]
    )
    return completion["choices"][0]["message"]["content"]
  
  except Exception as err:
    print (f"GPT4_request err: {err.__str__()}")
    return ""


def ChatGPT_request(prompt): 
  """
  Given a prompt and a dictionary of GPT parameters, make a request to OpenAI
  server and returns the response. 
  ARGS:
    prompt: a str prompt
    gpt_parameter: a python dictionary with the keys indicating the names of  
                   the parameter and the values indicating the parameter 
                   values.   
  RETURNS: 
    a str of GPT-3's response. 
  """
  # temp_sleep()
  try: 
    completion = openai.ChatCompletion.create(
    model=model,
    messages=[{"role": "user", "content": prompt}],

    )
    return completion["choices"][0]["message"]["content"]
  
  except Exception as err:
    print (f"ChatGPT_request err: {err.__str__()}")
    return ""


def GPT4_safe_generate_response(prompt, 
                                   example_output,
                                   special_instruction,
                                   repeat=3,
                                   fail_safe_response="error",
                                   func_validate=None,
                                   func_clean_up=None,
                                   verbose=False): 
  prompt = 'GPT-3 Prompt:\n"""\n' + prompt + '\n"""\n'
  prompt += f"Output the response to the prompt above in json. {special_instruction}\n"
  prompt += "Example output json:\n"
  prompt += '{"output": "' + str(example_output) + '"}'

  if verbose: 
    print ("CHAT GPT PROMPT")
    print (prompt)

  for i in range(repeat): 

    try: 
      curr_gpt_response = GPT4_request(prompt).strip()
      curr_gpt_response = trim_qwen3_think(curr_gpt_response).strip()
      end_index = curr_gpt_response.rfind('}') + 1
      curr_gpt_response = curr_gpt_response[:end_index]
      curr_gpt_response = json.loads(curr_gpt_response)["output"]
      
      if func_validate(curr_gpt_response, prompt=prompt): 
        return func_clean_up(curr_gpt_response, prompt=prompt)
      
      if verbose: 
        print ("---- repeat count: \n", i, curr_gpt_response)
        print (curr_gpt_response)
        print ("~~~~")

    except: 
      pass

  return False


def ChatGPT_safe_generate_response(prompt, 
                                   example_output,
                                   special_instruction,
                                   params,
                                   repeat=1,
                                   fail_safe_response="error",
                                   func_validate=None,
                                   func_clean_up=None,
                                   verbose=False): 
  # prompt = 'GPT-3 Prompt:\n"""\n' + prompt + '\n"""\n'
  # prompt = '"""\n' + prompt + '\n"""\n'
  # prompt += f"Output the response to the prompt above in json. {special_instruction}\n"
  # prompt += "Example output json:\n"
  # prompt += '{"output": "' + str(example_output) + '"}'

  if verbose: 
    print ("=========CHAT GPT PROMPT=============")
    print (prompt)
    print("=========CHAT GPT PROMPT=============")

  for i in range(repeat): 

    try: 
      curr_gpt_response = ChatGPT_QW3_request(prompt, params).strip()
      if curr_gpt_response == "":
        continue
      curr_gpt_response = trim_qwen3_think(curr_gpt_response).strip()
      # end_index = curr_gpt_response.rfind('}') + 1
      # curr_gpt_response = curr_gpt_response[:end_index]
      # curr_gpt_response = json.loads(curr_gpt_response)["output"]

      # print ("---ashdfaf")
      # print (curr_gpt_response)
      # print ("000asdfhia")
      
      if func_validate(curr_gpt_response, prompt=prompt): 
        return func_clean_up(curr_gpt_response, prompt=prompt)
      
      if verbose: 
        print ("---- repeat count: \n", i, curr_gpt_response)
        print (curr_gpt_response)
        print ("~~~~")

    except Exception as err:
      print(f'ChatGPT_safe_generate_response err: {err.__str__()}')

  return fail_safe_response


def ChatGPT_safe_generate_response_OLD(prompt,
                                       params,
                                   repeat=3,
                                   fail_safe_response="error",
                                   func_validate=None,
                                   func_clean_up=None,
                                   verbose=False): 
  if verbose: 
    print ("CHAT GPT PROMPT")
    print (prompt)

  for i in range(repeat): 
    try: 
      curr_gpt_response = ChatGPT_QW3_request(prompt, params).strip()
      if curr_gpt_response == "":
        continue
      curr_gpt_response = trim_qwen3_think(curr_gpt_response).strip()
      if func_validate(curr_gpt_response, prompt=prompt): 
        return func_clean_up(curr_gpt_response, prompt=prompt)
      if verbose: 
        print (f"---- repeat count: {i}")
        print (curr_gpt_response)
        print ("~~~~")

    except: 
      pass
  print ("FAIL SAFE TRIGGERED") 
  return fail_safe_response


# ============================================================================
# ###################[SECTION 2: ORIGINAL GPT-3 STRUCTURE] ###################
# ============================================================================

def GPT_request(prompt, gpt_parameter): 
  """
  Given a prompt and a dictionary of GPT parameters, make a request to OpenAI
  server and returns the response. 
  ARGS:
    prompt: a str prompt
    gpt_parameter: a python dictionary with the keys indicating the names of  
                   the parameter and the values indicating the parameter 
                   values.   
  RETURNS: 
    a str of GPT-3's response. 
  """
  temp_sleep()
  try: 
    response = openai.Completion.create(
                model=gpt_parameter["engine"],
                prompt=prompt,
                temperature=gpt_parameter["temperature"],
                top_p=gpt_parameter["top_p"],
                frequency_penalty=gpt_parameter["frequency_penalty"],
                presence_penalty=gpt_parameter["presence_penalty"],
                stream=gpt_parameter["stream"],
                # 貌似无效
                extra_body={
                    "enable_thinking": False,
                    "thinking_budget": 50
                },
    )
    return response.choices[0].text
  except Exception as err:
    print ("TOKEN LIMIT EXCEEDED:", err.__str__())
    return "TOKEN LIMIT EXCEEDED"


def generate_prompt(curr_input, prompt_lib_file): 
  """
  Takes in the current input (e.g. comment that you want to classifiy) and 
  the path to a prompt file. The prompt file contains the raw str prompt that
  will be used, which contains the following substr: !<INPUT>! -- this 
  function replaces this substr with the actual curr_input to produce the 
  final promopt that will be sent to the GPT3 server. 
  ARGS:
    curr_input: the input we want to feed in (IF THERE ARE MORE THAN ONE
                INPUT, THIS CAN BE A LIST.)
    prompt_lib_file: the path to the promopt file. 
  RETURNS: 
    a str prompt that will be sent to OpenAI's GPT server.  
  """
  if type(curr_input) == type("string"): 
    curr_input = [curr_input]
  curr_input = [str(i) for i in curr_input]

  with open(prompt_lib_file, "r" ,encoding='utf-8') as f:
    prompt = f.read()

  for count, i in enumerate(curr_input):   
    prompt = prompt.replace(f"!<INPUT {count}>!", i)
  if "<commentblockmarker>###</commentblockmarker>" in prompt: 
    prompt = prompt.split("<commentblockmarker>###</commentblockmarker>")[1]
  return prompt.strip()


def safe_generate_response(prompt, 
                           gpt_parameter,
                           repeat=5,
                           fail_safe_response="error",
                           func_validate=None,
                           func_clean_up=None,
                           verbose=False): 
  if verbose: 
    print (prompt)

  for i in range(repeat): 
    curr_gpt_response = ChatGPT_QW3_request(prompt, gpt_parameter).strip()
    print(f'*****current llm response: {curr_gpt_response}')
    if curr_gpt_response == "":
      continue
    gpt_response = trim_qwen3_think(curr_gpt_response).strip()
    if func_validate(gpt_response, prompt=prompt):
      return func_clean_up(gpt_response, prompt=prompt)
    if verbose: 
      print ("---- repeat count: ", i, gpt_response)
      print (gpt_response)
      print ("~~~~")
  return fail_safe_response


def trim_qwen3_think(response:str) -> str:
  output = response.strip().split("</think>")
  if len(output) == 2:
    return output[1]
  return output[0]

def get_embedding(text, model="multimodal-embedding-v1"):
  dashscope.api_key = openai_api_key
  text = text.replace("\n", " ")
  if not text:
    text = "this is blank"
  input = [{'text': text}]
  repeat = 5
  for i in range(repeat):
    try:
      resp = dashscope.MultiModalEmbedding.call(
        model=model,
        input=input
      )
      return resp.output['embeddings'][0]['embedding']
    except Exception as err:
      print("get embedding error:", err.__str__())


def get_safe_embedding(text: str, repeat=5):
  for i in range(repeat):
    embedding_result = get_embedding(text)
    if embedding_result == "":
      continue
    return embedding_result



if __name__ == '__main__':
  gpt_parameter = {"engine": openai_model, "max_tokens": 50,
                   "temperature": 0, "top_p": 1, "stream": False,
                   "frequency_penalty": 0, "presence_penalty": 0, 
                   "stop": ['"']}
  curr_input = ["driving to a friend's house"]
  prompt_lib_file = "prompt_template/test_prompt_July5.txt"
  prompt = generate_prompt(curr_input, prompt_lib_file)

  def __func_validate(gpt_response): 
    if len(gpt_response.strip()) <= 1:
      return False
    if len(gpt_response.strip().split(" ")) > 1: 
      return False
    return True
  def __func_clean_up(gpt_response):
    cleaned_response = gpt_response.strip()
    return cleaned_response

  output = safe_generate_response(prompt, 
                                 gpt_parameter,
                                 5,
                                 "rest",
                                 __func_validate,
                                 __func_clean_up,
                                 True)

  print (output)


def ChatGPT_QW3_request(prompt, params):
  """
  Given a prompt and a dictionary of GPT parameters, make a request to OpenAI
  server and returns the response.
  ARGS:
    prompt: a str prompt
    params: a python dictionary with the keys indicating the names of
                   the parameter and the values indicating the parameter
                   values.
  RETURNS:
    a str of GPT-3's response.
  """
  # temp_sleep()
  default_thinking_budget = 50
  default_max_tokens = 8191
  default_temperature = 0.6
  default_top_p = 0.95
  thinking_budget = params["thinking_budget"] if "thinking_budget" in params else default_thinking_budget
  max_tokens = params["max_tokens"] if "max_tokens" in params else default_max_tokens
  temperature = params["temperature"] if "temperature" in params else default_temperature
  top_p = params["top_p"] if "top_p" in params else default_top_p
  try:
    completion = openai.ChatCompletion.create(
    model=openai_model,
    messages=[{"role": "user", "content": prompt}],
    extra_body={
          "enable_thinking": True,
          "thinking_budget": 50
    },
    enable_thinking = True,
    thinking_budget = thinking_budget,
    stream = True,
    max_tokens = max_tokens,
    temperature = temperature,
    top_p = top_p
    )
    response = []
    reasoning_content = ""
    for chunk in completion:
        if not chunk.choices:
            print("\nUsage:")
            print(chunk.usage)
            continue
        if hasattr(chunk.choices[0].delta, "reasoning_content") and chunk.choices[0].delta.reasoning_content is not None:
            reasoning_content += chunk.choices[0].delta.reasoning_content
        if hasattr(chunk.choices[0].delta, "content") and chunk.choices[0].delta.content:
            response.append(chunk.choices[0].delta.content)
    print(f'<think> {reasoning_content} </think>')
    return "".join(response).strip()

  except Exception as err:
    print ("ChatGPT ERROR:", err.__str__())
    return ""




















