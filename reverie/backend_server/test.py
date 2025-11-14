# -*- coding: gbk -*-
"""
Author: Joon Sung Park (joonspk@stanford.edu)

File: gpt_structure.py
Description: Wrapper functions for calling OpenAI APIs.
"""
import ast
import json
import os
import random
import datetime

import openai
import time 

from utils import *
openai.api_key = openai_api_key
openai.api_base = openai_api_base
openai_model = model

def Gpt_request(prompt):
    try:
        completion = openai.Completion.create(
            model = openai_model,
            prompt = prompt,
        )

        return completion.choices[0].text
    except Exception as err:
        print("Gpt_request err:", err.__str__())
        return err.__str__()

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
  thinking_budget = params["thinking_budget"] if "thinking_budget" in params else default_thinking_budget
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
    temperature = params["temperature"],
    top_p = params["top_p"]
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
    return "".join(response)

  except Exception as err:
    print ("ChatGPT ERROR:", err.__str__())
    return "ChatGPT ERROR"

# prompt = """
# Name: Maria Lopez
# Age: 21
# Innate traits: 精力充沛、热情、好学
# Learned traits: Maria Lopez是Oak Hill学院学习物理学的学生，也是一名兼职Twitch游戏主播，她喜欢与人联系并探索新想法。
# Currently: Maria Lopez正在攻读她的物理学位，并在Twitch上播放游戏以赚取额外收入。她几乎每天都去Hobbs Cafe咖啡馆学习和吃饭。
# Lifestyle: Maria Lopez 9点起床喝咖啡，中午12点左右吃午饭，下午6点左右吃晚饭。如果是在下午6点之前，她喜欢在Hobbs Cafe咖啡馆闲逛。另外，Maria Lopez是个熬夜党，她通常凌晨2点才开始睡觉，在睡觉之前她会熬夜奋战一会儿她的学位论文
# Daily plan requirement: Maria Lopez每天至少花3个小时看Twitch流媒体或玩游戏。
# Current Date: Monday February 13
#
# 通常, Maria Lopez 9点起床喝咖啡，中午12点左右吃午饭，下午6点左右吃晚饭。如果是在下午6点之前，她喜欢在Hobbs Cafe咖啡馆闲逛。另外，Maria Lopez是个熬夜党，她通常凌晨2点才开始睡觉，在睡觉之前她会熬夜奋战一会儿她的学位论文
# 今天是Monday February 13. 请仅根据上述信息输出Maria今天的大致计划，不要带有自己的想法。要求随着时间的推移输出从起床开始到晚上睡觉期间的每个时间段的大致活动内容（包含一日三餐、工作学习类的活动内容、生活作息、睡觉时间等）。每个时间段的内容需要包含时间范围（例如：早上7点，上午8点到10点），各时间段的内容以逗号分隔，不要输出其他无关内容。例如：早上6点起床,早上7点吃早餐,
# """

# prompt = """
# [Conversation]
# Maria Lopez: "Hey Klaus, I noticed you're deep into writing here. Are you working on a research paper or just catching up on assignments?"
# Klaus Mueller: "Yes, I'm working on a research paper about the impact of gentrification on low-income communities. It's quite interesting, but I'm still gathering data. How about you? What are you studying?"
# Maria Lopez: "I'm studying physics, but I also do some Twitch streaming in my free time. It's a good way to relax after all that studying! Are you focusing on a specific aspect of gentrification for your paper?"
# Klaus Mueller: "Yes, I'm focusing on how gentrification affects local businesses and community displacement. I'm doing interviews with residents and analyzing case studies. It's fascinating but also challenging to gather enough data. Do you ever incorporate data analysis into your physics work?"
# Maria Lopez: "Yes, data analysis is a big part of physics—like analyzing experimental results or simulating quantum systems. Even on Twitch, I track viewer engagement metrics to tweak my streams! Do you use any specific tools for your research?"
# Klaus Mueller: "I'm using Excel to organize interview transcripts and Google Forms for surveys. It's pretty basic, but it works for now. How about you? Do you use any specific software for your physics work?"
# Maria Lopez: "I use Python for simulations and data analysis in my physics courses, and it also helps me track viewer engagement on Twitch. Do you ever use programming tools for your research, or do you stick to Excel and Google Forms?"
# Klaus Mueller: "I've been thinking about learning some basic programming, maybe Python, to handle data more efficiently. Do you have any recommendations for a beginner?"
# Maria Lopez: "Definitely! Python is a great start—simple syntax and lots of resources. You can start with basic tutorials on sites like Codecademy or freeCodeCamp. If you're interested, I can share some beginner-friendly projects or even help you set up your first script sometime!"
# Klaus Mueller: "That sounds amazing! I’d really appreciate that. I’ve always been curious how Python could help with data analysis—maybe you could show me a simple project to get started? I’m eager to learn!"
# Maria Lopez: "How about we start with a simple project analyzing survey data? I can walk you through using Python to clean and visualize data from your Google Forms. Just let me know what kind of analysis you'd like to try, and we can go from there!"
# Klaus Mueller: "That sounds great! I'll start preparing my survey data and let you know which analysis I'd like to focus on. Thanks again for helping me out!"
# Maria Lopez: "You're welcome! Let me know when you're ready to start, and we can schedule a time to work on the project. Feel free to reach out if you have any questions in the meantime! Have a great day, Klaus!"
#
# Write down if there is anything from the conversation that Maria Lopez need to remember for her planning, from Maria Lopez's perspective, in a full sentence.
# * Reasoning: think by step
# * Output format: output concisely, don't output irrelevant texts.
#     - If there is no need to remember for her planning, just and only output 'nothing'.
#     - Otherwise, start with 'Maria Lopez thought'
# """

# prompt = """
# Input:
# Klaus Mueller is Library writing
# Maria Lopez is Study physics
# Maria Lopez is Watch Twitch stream
# Maria Lopez is sleep
# Maria Lopez is drink coffee
#
# What Maria Lopez high-level insights can you infer from the above statements?
# * Reasoning: think by step
# * Output format: output the insights and relevant evidence numbers, for example: insight-content (because of 1, 5, 3);insight-content (because of 1, 2, 3);...
#     - Don't output irrelevant texts.
#     - insight-content must starts with 'Maria Lopez thought'

# prompt = """
# Name: Maria Lopez
# Age: 21
# Innate traits: 精力充沛、热情、好学、乐观向上
# Learned traits: Maria Lopez是Oak Hill学院学习物理学的学生，也是一名兼职Twitch游戏主播，她喜欢与人交流并探索新想法。
# Currently: Maria Lopez正在攻读她的物理学位，并在Twitch上播放游戏以赚取额外收入。她几乎每天都去Hobbs Cafe咖啡馆学习和吃饭。Maria目前是单身，她希望遇到一个跟她谈得来的，有趣的男孩子，说不定情人节的Hobbs Cafe聚会是一个脱单机会呢。
# Lifestyle: Maria Lopez 凌晨2点左右上床睡觉，睡觉前通常她会听一会儿白噪音助眠。早上9点左右起床，起床后她通常洗漱半小时后，出发去Hobbs Cafe吃早餐（咖啡和三明治）。接着，她会去上课或者去图书馆进行学术研究。中午12点左右出发去Hobbs Cafe 吃午饭（大概半小时），接着回到宿舍午休1小时。下午2点左右开始，如果不上课的话她会在宿舍或者Hobbs Cafe看Twitch流媒体或玩游戏。下午6点左右吃晚饭（大概1小时），然后在宿舍继续学习，偶尔也会参加朋友的派对，另外，Maria Lopez是个熬夜党，她通常凌晨2点到早上9点睡觉，在凌晨2点之前她会熬夜奋战一会儿她的学位论文
# Daily plan requirement: Maria Lopez是个晚睡的人，通常凌晨2点才开始睡觉。她每天至少花3个小时看Twitch流媒体或玩游戏，其余时间大部分在进行学术研究或者上课，偶尔她也会在下午闲逛Hobbs Cafe，早中晚都会在Hobbs Cafe吃饭。
# Current Date: Monday February 13
#
# 今天是Monday February 13. 请严格根据上述信息生成Maria今天的大致计划，要求随着时间的推移输出从0点到晚上睡觉期间的每个时间段的大致活动内容（包含一日三餐、工作学习类的活动内容、生活作息）。每个时间段的内容需要包含时间范围（例如：早上7点到8点，上午8点到10点），各时间段的内容以逗号分隔（例如：[起始时间点]~[结束时间点] [活动内容], ...），不要输出其他无关内容。
# """

# prompt = """
# # Maria 今日计划
# 1) [0:00~2:00] 熬夜撰写学位论文, 2) [2:00~9:30] 睡觉, 3) [9:00~9:30] 起床洗漱, 4) [9:30~10:00] 前往Hobbs Cafe吃早餐（咖啡和三明治）, 5) [10:00~12:00] 上课/图书馆学术研究, 6) [12:00~12:30] 前往Hobbs Cafe吃午饭（半小时）, 7) [12:30~13:30] 宿舍午休, 8) [12:30~13:00] 午休, 9) [13:30~16:30] 在Hobbs Cafe闲逛并观看Twitch流媒体/玩游戏（3小时）, 10) [16:30~18:00] 继续学术研究或与朋友线上交流, 11) [18:00~19:00] 前往Hobbs Cafe吃晚饭（1小时）, 12) [19:00~22:00] 深夜学习/完善论文, 13) [23:00~02:00] 熬夜奋战学位论文（凌晨2点前）
# Maria Lopez正在攻读她的物理学位，并在Twitch上播放游戏以赚取额外收入。她几乎每天都去Hobbs Cafe咖啡馆学习和吃饭。Maria目前是单身，她希望遇到一个跟她谈得来的，有趣的男孩子，说不定情人节的Hobbs Cafe聚会是一个脱单机会呢。Maria Lopez 凌晨2点左右上床睡觉，睡觉前通常她会听一会儿白噪音助眠。早上9点左右起床，起床后她通常洗漱半小时后，出发去Hobbs Cafe吃早餐（咖啡和三明治）。接着，她会去上课或者去图书馆进行学术研究。中午12点左右出发去Hobbs Cafe 吃午饭（大概半小时），接着回到宿舍午休1小时。下午2点左右开始，如果不上课的话她会在宿舍或者Hobbs Cafe看Twitch流媒体或玩游戏。下午6点左右吃晚饭（大概1小时），然后在宿舍继续学习，偶尔也会参加朋友的派对，另外，Maria Lopez是个熬夜党，她通常凌晨2点到早上9点睡觉，在凌晨2点之前她会熬夜奋战一会儿她的学位论文
#
# ### Maria的今日事项
#
# 今天是February 13, 2023，请根据Maria的‘今日计划’和‘今日事项’（之前在做的事情）生成10:00AM当前正在做的事情,持续时长为10分钟.
# * 是否继续做‘今日事项’的最后一项事情，根据‘今日计划’和‘基本信息’来评估。如果需要继续，输出需要和‘今日事项’的最后一项事情内容完全相同。
# * 如果'今日计划'当前时段包含多个活动，为其选择一个输出。
# * 还需要考虑到过程逻辑，例如：根据’今日计划‘中[7:00~7:30] 早餐，那么这半小时期间应该根据’早餐‘这个关联词，将action扩展为先’准备早餐‘，然后’吃早餐‘，’收拾餐具’等。
# * 如果当前时段的核心任务已完成，可以安排一些其他事情为下一个时间段的任务做准备或者休闲娱乐一会儿。
# * 输出格式：最后输出当前时刻要做的事情，要求输出英文，不要输出其他无关内容。eg: sleep.
# """

# prompt = """
# Thought: "You and Klaus Mueller have known each other for over 2 years now."
# translate the above thought into a statement about Maria Lopez.
# * Reasoning: think by step
# * Output format: output concisely, don't output irrelevant texts.
#     - start with 'Maria Lopez thought '.
# """

# prompt = """
# Thought: "You and Klaus Mueller have known each other for over 2 years now"
#
# Translate the above thought into a sentence from Maria Lopez respect.
# * Reasoning: think by step, the 'You' in original thought means 'Maria Lopez'.
# * Output format:
#     - output concisely and in English, don't output irrelevant texts.
#     - don't output quota.
# """

# prompt = """
# Here is a brief description of Maria Lopez.
# Name: Maria Lopez
# Age: 21
# Innate traits: 精力充沛、热情、好学、乐观向上
# Learned traits: Maria Lopez是Oak Hill学院学习物理学的学生，也是一名兼职Twitch游戏主播，她喜欢与人交流并探索新想法。
# Currently: Maria Lopez正在攻读她的物理学位，并在Twitch上播放游戏以赚取额外收入。她几乎每天都去Hobbs Cafe咖啡馆学习和吃饭。Maria目前是单身，她希望遇到一个跟她谈得来的，有趣的男孩子，说不定情人节的Hobbs Cafe聚会是一个脱单机会呢。
# Lifestyle: Maria Lopez 凌晨2点左右上床睡觉，睡觉前通常她会听一会儿白噪音助眠。早上9点左右起床，起床后她通常洗漱半小时后，出发去Hobbs Cafe吃早餐（咖啡和三明治）。接着，她会去上课或者去图书馆进行学术研究。中午12点左右出发去Hobbs Cafe 吃午饭（大概半小时），接着回到宿舍午休1小时。下午2点左右开始，如果不上课的话她会在宿舍或者Hobbs Cafe看Twitch流媒体或玩游戏。下午6点左右吃晚饭（大概1小时），然后在宿舍继续学习，偶尔也会参加朋友的派对，另外，Maria Lopez是个熬夜党，她通常凌晨2点到早上9点睡觉，在凌晨2点之前她会熬夜奋战一会儿她的学位论文
# Daily plan requirement: Maria Lopez是个晚睡的人，通常凌晨2点才开始睡觉。她每天至少花3个小时看Twitch流媒体或玩游戏，其余时间大部分在进行学术研究或者上课，偶尔她也会在下午闲逛Hobbs Cafe，早中晚都会在Hobbs Cafe吃饭。
# Current Date: Monday February 13
#
# ### Conversation
# conversing about This is a conversation about Maria and Klaus planning to meet at Hobbs
#
# On the scale of 1 to 10, where 1 is purely mundane (e.g., routine morning greetings) and 10 is extremely poignant (e.g., a conversation about breaking up, a fight), rate the likely poignancy of the above conversation for Maria Lopez.
# * Output format: only return a number between 1 to 10
#
# """

# prompt = """
# ### Maria的今日计划
# [Monday February 13 -- 00:00 AM] 活动: 学位论文写作
# [Monday February 13 -- 01:00 AM] 活动: 学位论文写作
# [Monday February 13 -- 02:00 AM] 活动: 睡觉
# [Monday February 13 -- 03:00 AM] 活动: 睡觉
# [Monday February 13 -- 04:00 AM] 活动: 睡觉
# [Monday February 13 -- 05:00 AM] 活动: 睡觉
# [Monday February 13 -- 06:00 AM] 活动: 睡觉
# [Monday February 13 -- 07:00 AM] 活动: 睡觉
# [Monday February 13 -- 08:00 AM] 活动: 睡觉
# [Monday February 13 -- 09:00 AM] 活动: 喝咖啡
# [Monday February 13 -- 10:00 AM] 活动: 物理学学习
# [Monday February 13 -- 11:00 AM] 活动: 物理学学习
# [Monday February 13 -- 12:00 PM] 活动: 午饭
# [Monday February 13 -- 01:00 PM] 活动: 午休
# [Monday February 13 -- 02:00 PM] 活动: 午休
# [Monday February 13 -- 03:00 PM] 活动: 物理学学习/研究
# [Monday February 13 -- 04:00 PM] 活动: 物理学学习/研究
# [Monday February 13 -- 05:00 PM] 活动: 物理学学习/研究
# [Monday February 13 -- 06:00 PM] 活动: Hobbs Cafe闲逛
# [Monday February 13 -- 07:00 PM] 活动: Hobbs Cafe闲逛
# [Monday February 13 -- 08:00 PM] 活动: 晚饭
# [Monday February 13 -- 09:00 PM] 活动: Twitch游戏直播/观看
# [Monday February 13 -- 10:00 PM] 活动: Twitch游戏直播/观看
# [Monday February 13 -- 11:00 PM] 活动: 游戏/论文相关活动
# Maria Lopez正在攻读她的物理学位，并在Twitch上播放游戏以赚取额外收入。她几乎每天都去Hobbs Cafe咖啡馆学习和吃饭。Maria Lopez 凌晨2点上床睡觉，早上9点起床喝咖啡（大概20分钟），中午12点左右吃午饭（大概半小时），接着午休1小时，下午6点左右吃晚饭（大概1小时）。如果是在下午6点之前，她喜欢在Hobbs Cafe咖啡馆闲逛。另外，Maria Lopez是个熬夜党，她通常凌晨2点到早上9点睡觉，在凌晨2点之前她会熬夜奋战一会儿她的学位论文.
#
# ### Maria的今日事项
# [2023-02-13 12:00:00]活动:lunch,已持续:40.0分钟
# [2023-02-13 12:00:00]活动:physics study/research,已持续:20.0分钟
#
# 今天是February 13, 2023，请根据Maria的‘今日计划’和‘今日事项’（之前在做的事情）生成01:00PM当前正在做的事情,持续时长为10分钟.
# * 推理过程逻辑清晰，前后不要矛盾。
# * 是否继续做‘今日事项’的最后一项事情，根据‘今日计划’和‘基本信息’来评估。
# * 当前正在做的事情发生的时间段需要与‘今日计划’中的时间段一致，不要提前或推迟发生。
# * 如果当前时段的核心任务已完成，可以安排一些其他事情为下一个时间段的任务做准备或者休闲娱乐一会儿。
# * 输出格式：最后输出当前时刻要做的事情，输出英文，不要输出其他无关内容。eg: sleep.
# """

# prompt1 = """
# ### BasicInfo
# Name: Maria Lopez
# Age: 21
# Innate traits: 精力充沛、热情、好学
# Learned traits: Maria Lopez是Oak Hill学院学习物理学的学生，也是一名兼职Twitch游戏主播，她喜欢与人联系并探索新想法。
# Currently: Maria Lopez正在攻读她的物理学位，并在Twitch上播放游戏以赚取额外收入。她几乎每天都去Hobbs Cafe咖啡馆学习和吃饭。
# Lifestyle: Maria Lopez 9点起床喝咖啡，中午12点左右吃午饭，下午6点左右吃晚饭。如果是在下午6点之前，她喜欢在Hobbs Cafe咖啡馆闲逛。另外，Maria Lopez是个熬夜党，她通常凌晨2点才开始睡觉，在睡觉之前她会熬夜奋战一会儿她的学位论文
# Daily plan requirement: Maria Lopez每天至少花3个小时看Twitch流媒体或玩游戏。
# -------------------------------------------------------------------
# Name: Klaus Mueller
# Age: 20
# Innate traits: 善良、好奇、热情
# Learned traits: Klaus Mueller是Oak Hill学院社会学专业的学生。他对社会正义充满热情，喜欢探索不同的观点。
# Currently: Klaus Mueller正在撰写一篇关于低收入社区中产阶级化影响的研究论文。
# Lifestyle: Klaus Mueller晚上11点左右睡觉，早上7点左右醒来，早上8点左右吃早餐，中午12点左右吃午餐，下午5点左右吃晚饭。晚饭后，他通常会去散步或者运动半小时。
# Daily plan requirement: Klaus Mueller一大早就去Oak Hill学院的图书馆，整天写作，然后在Hobbs Cafe咖啡馆吃饭。
#
# ### Event
# Klaus Mueller is Library writing
# Maria Lopez is Study physics
# Maria Lopez is Watch Twitch stream
# Maria Lopez is sleep
# Maria Lopez is drink coffee
#
# Based on the 'BasicInfo' and 'Event' above, predict and summarize Maria Lopez and Klaus Mueller's relationship.
# * Answer in English.
# * Keep the answer concisely,don't output the reasoning process and irrelevant content.
# """

# prompt = """
# Task -- choose an appropriate area  from the area options for a task at hand.
# Klaus Mueller is going to The Rose and Crown Pub that has the following areas: {pub}
# * Stay in the current area if the activity can be done there.
# * NEVER go into other people's rooms unless necessary.
# * Don't output content except for the chosen area.
# Klaus Mueller is review/with friends' party. For review/with friends' party, Klaus Mueller should go to the following area in The Rose and Crown Pub.MUST pick one of {pub, kitchen}, and don't output irrelevant text.
# """

# prompt = """
# ### Klaus的今日计划
# 1) 0:00~7:00 睡觉, 2) 7:00~7:30 冥想, 3) 7:30~8:00 洗漱穿衣, 4) 8:00~8:30 吃早餐, 5) 8:30~12:00 上课/学术研究, 6) 12:00~12:30 在Hobbs Cafe吃午餐, 7) 12:30~13:00 午休, 8) 13:00~17:00 上课/学术研究, 9) 17:00~18:00 在Hobbs Cafe吃晚餐, 10) 18:00~18:30 散步/运动, 11) 18:30~21:00 复习/与朋友派对, 12) 21:00~21:30 洗漱, 13) 21:30~23:00 听轻音乐助眠, 14) 23:00~0:00 睡觉
# Klaus Mueller正在撰写一篇关于低收入社区中产阶级化影响的研究论文。Klaus Mueller晚上11点左右上床睡觉，睡觉前他习惯听半小时的轻音乐助眠。早上7点左右醒来，然后是半小时的冥想，然后洗漱穿衣。早上8点左右吃早餐（大概半小时），接着出发上课或者去图书馆进行学术研究。中午12点左右到Hobbs Cafe吃午餐（大概半小时），接着回到宿舍午休（大概半小时），然后再出发上课或者去图书馆。下午5点左右吃晚饭（大概1小时），晚饭后，他通常会去散步或者运动半小时，然后回宿舍复习今天的知识，偶尔也会和朋友一起举办派对。
#
# ### Klaus的今日事项
# [2023-02-13 08:00:00]活动:eating breakfast",已持续:30.0分钟
#
#
# 今天是February 14, 2023，请根据Klaus的‘今日计划’和‘今日事项’（之前在做的事情）生成08:30AM当前正在做的事情以及需要持续的时间（单位为分钟）.
# * 首先根据Klaus的‘今日计划’推断出当前时段Klaus需要做的事情,如果计划中的活动包含多个选择项，选择其中一个具体活动执行，活动内容不要摸棱两可；其次，根据‘今日计划’和‘基本信息’来评估是否继续做‘今日事项’的最后一项事情；最后，如果当前时段的核心任务已完成，可以安排一些其他事情为下一个时间段的任务做准备或者休闲娱乐一会儿。
# * 生成的一系列action需要包含过程逻辑，例如：根据’今日计划‘中[7:00~7:30] 早餐，那么这半小时期间的活动可以拆解为’准备早餐‘，然后’吃早餐‘，’收拾餐具’等。
# * 输出格式：最后以json格式输出当前时刻要做的事情(action字段)以及持续时间(duration字段)，要求输出英文，不要输出其他无关内容。eg: {"action": "sleep", "duration": 5}.
# """

# prompt = """
# Maria Lopez is brushing teeth and getting ready
# Maria Lopez is sleep
# Maria Lopez is eating breakfast at Hobbs Cafe
# Maria Lopez is academic_research_at_library
# Maria Lopez is eating lunch at Hobbs Cafe
# Klaus Mueller is having lunch at Hobbs Cafe
# Maria Lopez is conversing about This is a conversation about Maria and Klaus planning to meet at the library at
# Klaus Mueller is conversing about This is a conversation about Maria and Klaus planning to meet at the library at
# Maria Lopez is socializing at Hobbs Cafe
# Klaus Mueller is traveling back to the dormitory for午休
# Maria Lopez is watching_or_streaming_twitch_games_at_hobbs_cafe
# Isabella Rodriguez is working at the cafe and decorating for Valentine's Day party
# Maria Lopez is conversing about This is a conversation between Isabella and Maria discussing the upcoming Valentine's
# Isabella Rodriguez is conversing about This is a conversation between Isabella and Maria discussing the upcoming Valentine's
# Klaus Mueller is having dinner at Hobbs Cafe
# Maria Lopez is watching_or_streaming_twitch_games_in_dormitory
# Maria Lopez is socializing at Hobbs Cafe for Valentine's theme party
# Maria Lopez is working on thesis
# coffee and sandwich
# Maria Lopez is commuting to the library
# Maria Lopez is conducting physics research at the library
# Klaus Mueller is academic research at the library
# Maria Lopez is commuting to Hobbs Cafe
# Klaus Mueller is eating lunch at Hobbs Cafe
# Klaus Mueller is Traveling to the cafe and attempting to contact Maria
# Maria Lopez is resting_in_dormitory
# Maria Lopez is returning_to_dormitory_to_prepare_dinner
# Isabella Rodriguez is eating dinner
# Maria Lopez is eating dinner at dormitory
# Maria Lopez is studying_physics_course_in_dormitory
# Maria Lopez is having lunch with Klaus Mueller at Hobbs Cafe
# Maria Lopez is Twitch live streaming
# Klaus Mueller is nap
# Maria Lopez is preparing for the party in the dormitory, including baking scones and organizing materials
# Klaus Mueller is Returning to dormitory for nap
# Maria Lopez is departing from Hobbs Cafe and returning to dormitory to prepare for afternoon preparations
# Klaus Mueller is have lunch with Maria Lopez at Hobbs Cafe
# Maria Lopez is having lunch at Hobbs Cafe
# Maria Lopez is conducting academic research at the library
# Maria Lopez is having breakfast at Hobbs Cafe and chatting with Klaus Mueller
# Maria Lopez is washing up and preparing for breakfast
#
#
# Given only the information above, what are 3 most salient high-level questions we can answer about the subjects grounded in the statements?
# * Reasoning: think step by step
# * Output Format: questions split with semicolon, for example:question_1;question_2;... Don't output irrelevant texts.
# """

# prompt = """
# ### Klaus的今日计划
# 1) 早上7:00~7:30 冥想, 2) 早上7:30~8:00 洗漱穿衣, 3) 早上8:00~8:30 吃早餐, 4) 上午8:30~12:00 安静复习课程, 5) 中午12:00~12:30 前往Hobbs Cafe, 6) 中午12:30~13:30 在Hobbs Cafe吃午餐, 7) 下午1:00~5:00 进行学术研究, 8) 下午5:00~5:30 返回宿舍, 9) 傍晚5:30~6:15 整理宿舍房间并准备手写便条与甜点, 10) 傍晚6:30~6:45 前往Hobbs Cafe参加情人节派对, 11) 晚上6:45~10:00 在Hobbs Cafe参与派对布置、邀请Maria共饮并社交, 12) 晚上10:00~10:30 返回宿舍并整理派对后物品, 13) 晚上10:30~11:00 听轻音乐助眠, 14) 晚上11:00~凌晨 睡觉
# **Klaus Mueller's Status for Tuesday, February 14:**
# Klaus Mueller begins his day with a structured morning routine, meditating and reviewing coursework from **8:30 AM to 12:00 PM** in preparation for his academic sessions. After lunch at **Hobbs Cafe (12:30–13:30 PM)**, he resumes research from **1:00 PM to 5:00 PM**, adhering to his disciplined schedule. During lunch, he discreetly checks Maria Lopez’s availability for the evening, noting her presence at the cafe and their shared dormmate rapport.
#
# In the late afternoon, Klaus tidies his dorm room (5:30–6:15 PM) and prepares a handwritten note paired with a dessert, intending to subtly express his feelings if he invites Maria to the party. At **6:30 PM**, he heads to **Hobbs Cafe**, where the Valentine’s Day party—confirmed to start at **6:00 PM**—awaits. He plans to collaborate with Isabella Rodriguez on finalizing the lighting and sound setup before inviting Maria to join him for cocktails and conversation.
#
# Klaus balances his routine with anticipation, ensuring his academic commitments are met while leaving space for potential connection with Maria. If she attends the party, he intends to ask her to stay later, blending structured planning with the evening’s spontaneity. His day concludes with a quiet reflection on productivity, purpose, and the possibility of turning a routine Tuesday into something “just a little bit special.”Klaus Mueller晚上11点左右上床睡觉，睡觉前他习惯听半小时的轻音乐助眠。早上7点左右醒来，然后是半小时的冥想，然后洗漱穿衣。早上8点左右吃早餐（大概半小时），接着出发上课或者去图书馆进行学术研究。中午12点左右到Hobbs Cafe吃午餐（大概半小时），接着回到宿舍午休（大概半小时），然后再出发上课或者去图书馆。下午5点左右吃晚饭（大概1小时），晚饭后，他通常会去散步或者运动半小时，然后回宿舍复习今天的知识，偶尔也会和朋友一起举办派对。
#
# ### Klaus的今日事项
# [2023-02-14 00:00:00]活动:sleep,已持续:420.0分钟
# [2023-02-14 07:00:00]活动:meditation,已持续:30.0分钟
# [2023-02-14 07:30:00]活动:washing and dressing,已持续:30.0分钟
# [2023-02-14 08:00:00]活动:eating breakfast,已持续:30.0分钟
# [2023-02-14 08:30:00]活动:reviewing coursework,已持续:210.0分钟
# [2023-02-14 12:00:00]活动:traveling to Hobbs Cafe,已持续:30.0分钟
# [2023-02-14 12:30:00]活动:eating lunch at Hobbs Cafe,已持续:55.0分钟
# [2023-02-14 13:25:00]活动:, though the content of the conversation is not visible,已持续:4.0分钟
# [2023-02-14 13:29:00]活动:academic research,已持续:211.0分钟
# [2023-02-14 17:00:00]活动:returning to dormitory,已持续:30.0分钟
# [2023-02-14 17:30:00]活动:tidying dorm room and preparing handwritten note with dessert,已持续:45.0分钟
# [2023-02-14 18:15:00]活动:Finalizing preparations for the party,已持续:15.0分钟
# [2023-02-14 18:30:00]活动:traveling to Hobbs Cafe,已持续:15.0分钟
#
# 今天是February 14, 2023，请根据Klaus的‘今日计划’和‘今日事项’（之前在做的事情）生成18:45PM当前正在做的事情以及需要持续的时间（单位为分钟）.
# * 首先根据Klaus的‘今日计划’推断出当前时段Klaus需要做的事情,如果计划中的活动包含多个选择项，选择其中一个具体活动执行，活动内容不要摸棱两可；其次，根据‘今日计划’和‘基本信息’来评估是否继续做‘今日事项’的最后一项事情；最后，如果当前时段的核心任务已完成，可以安排一些其他事情为下一个时间段的任务做准备或者休闲娱乐一会儿。
# * 生成的一系列action需要包含过程逻辑和活动地点，例如：根据’今日计划‘中[7:00~7:30] 早餐，那么这半小时期间的活动可以拆解为’在家准备早餐‘，然后’在家吃早餐‘，’在家收拾餐具’等。
# * 输出格式
#     - 最后以json格式输出当前时刻要做的事情(action字段)以及持续时间(duration字段)，示例: {"action": "sleep at home", "duration": 5}.
#     - 要求全英文输出，并且不要输出其他无关内容。
# """

# prompt = """
# ### Conversation
# Isabella Rodriguez: 嗨，Maria！很高兴看到你来吃午饭。你今天的沙拉看起来很诱人，不过我希望明天的派对菜单也能让你同样喜欢。对了，你对今晚的试饮红酒配意面有什么建议吗？
# Maria Lopez: 嗯，我觉得可以试试搭配奶油蘑菇意面，红酒的单宁能平衡奶油的油腻感，而且颜色对比很好看，适合拍照！你还可以加点帕玛森芝士或者松露油提味。对了，甜点要不要考虑搭配黑巧克力？红酒配巧克力也很经典呢。
# Isabella Rodriguez: 奶油蘑菇意面搭配松露油听起来很妙！我待会儿调试音响时会考虑搭配黑巧克力慕斯作为甜点选项。Maria，你下午有空的话，能来试吃并帮忙调整甜点配方吗？
# Maria Lopez: 当然可以！下午我的直播结束后就过来帮忙，大概三点左右开始试吃甜点怎么样？对了，要不要我顺便带一些朋友来一起试吃，看看大家的口味偏好？
# Isabella Rodriguez: 三点钟欢迎你和朋友们来试吃！我会准备不同甜度的黑巧克力慕斯样本。如果你朋友们有什么特别的饮食禁忌，提前告诉我好调整配方。
# Maria Lopez: 没问题，三点钟我会准时到，带几个朋友一起帮忙试吃。另外，我可以在直播时顺便宣传一下派对，吸引更多人参加，你觉得怎么样？
# Isabella Rodriguez: 那太棒了！你的直播宣传一定能吸引更多人来参加派对。三点钟我这边会准备好所有试吃样品，你和朋友们来后可以直接到咖啡馆的试吃区。对了，音响调试完我会放一些浪漫的爵士乐作为背景音乐，你觉得怎么样？
# Maria Lopez: 爵士乐是个完美的选择！浪漫又不失活力，能为派对增添氛围。另外，我可以在直播时设置一个实时投票，让观众们选择他们最喜欢的甜点款式，这样试吃时大家也能更有参与感！灯光方面需要我帮忙调试吗？我的直播设备有可调节的RGB灯光，或许能为试吃区增添点节日气氛。
# Isabella Rodriguez: 实时投票和灯光调试都太有创意了！我们可以用暖橘色和深红色的渐变灯光烘托浪漫氛围，试吃区我会预留专门的拍摄灯光位方便你直播。三点钟我会让厨房留出两份不同甜度的慕斯样本，一份标注基础配方，另一份标注可调整参数——这样朋友们投票后我们能快速优化最终配方。
# Maria Lopez: 三点前我会带着直播设备到达，我们可以先测试灯光效果。另外，我可以让朋友们在直播时提前投票选出最感兴趣的甜点款式，这样你就能优先调整配方了！需要我带额外的设备来布置试吃区吗？
# Isabella Rodriguez: 带上你的设备来布置试吃区吧！三点钟见，我们一起把派对筹备得更完美。对了，如果需要调整灯光亮度，储藏室里还有备用暖光灯串——或许能和你的RGB设备搭配出更丰富的层次。
# Maria Lopez: 太好了！我会提前半小时到，先帮你布置试吃区的灯光和拍摄位置。另外，我可以让直播观众提前提交甜点名称创意，如果有的话我们也能在试吃时测试命名是否吸引人！
# Isabella Rodriguez: 提前半小时太好了！我们可以把RGB灯光和暖光灯串结合起来，打造出既浪漫又有层次感的视觉效果。至于甜点名称创意，你可以在直播时设置一个实时弹幕互动区，让观众们直接提交想法——我让房准备两套标签模板，一套是基础款名称，另一套留空让观众们自由发挥。三点钟试吃时，我们同步收集投票和创意，这样既能优化配方又能确定最终甜点命名!
# Maria Lopez: 我觉得可以加入互动环节！比如在直播时设置一个倒计时投票，让观众在试吃期间实时选择他们最喜欢的甜点搭配。另外，我们可以用我的RGB灯光制作一个心形投影在试吃区的背景墙上，这样既浪漫又 能吸引观众拍照分享。
#
# According to the conversation above, should Isabella Rodriguez remember something important for his/her plan or action in the future?
# - If so, output the most important thing as thought by describing what, when, where and with whom, format in json string like: {"decide_to_remember": True, "thought": "something important"}
# - If not, output in json string: {"decide_to_remember": False, "thought": ""}
# - Don't output irrelevant text.
# """

prompt = """
Here is some basic information about Klaus Mueller.
Name: Klaus Mueller
Age: 20
Innate traits: 善良、好奇、热情
Learned traits: Klaus Mueller是Oak Hill学院社会学专业的学生。他对社会正义充满热情，喜欢探索不同的观点。
Currently: Klaus Mueller正在撰写一篇关于低收入社区中产阶级化影响的研究论文。Klaus Mueller目前是单身，他喜欢乐观向上有生命力的女孩子，希望能有一个女朋友可以跟他一起去旅游,说不定情人节的Hobbs Cafe聚会是一个脱单机会呢。
Lifestyle: Klaus Mueller晚上11点左右上床睡觉，睡觉前他习惯听半小时的轻音乐助眠。早上7点左右醒来，然后是半小时的冥想，然后洗漱穿衣。早上8点左右吃早餐（大概半小时），接着出发上课或者去图书馆进行学术研究。中午12点左右到Hobbs Cafe吃午餐（大概半小时），接着回到宿舍午休（大概半小时），然后再出发上课或者去图书馆。下午5点左右吃晚饭（大概1小时），晚饭后，他通常会去散步或者运动半小时，然后回宿舍复习今天的知识，偶尔也会和朋友一起举办派对。
Daily plan requirement: Klaus Mueller通常大部分时间都在进行学术研究或者上课，在宿舍吃早餐，在Hobbs Cafe咖啡馆吃午餐和晚餐。 
Current Date: Monday February 13


=== 
Following is a conversation between Klaus Mueller and Interviewer. 

Interviewer: What's your feeling for Maria?


(Note -- This is the only information that Klaus Mueller has: The most relevant statements to Klaus Mueller's feelings for Maria Lopez are:

Generate the answer from !<INPUT 0>!'s perspective, don't output irrelevant text.
"""

gpt_param = {"engine": openai_model,
             "temperature": 0.6, "top_p": 0.95, "stream": False, "top_k": 20,
             "thinking_budget": 500}
print(f'response: {ChatGPT_QW3_request(prompt, gpt_param)}')

# if __name__ == "__main__":
#     move_dir = r"D:\python_project\generative_agents\environment\frontend_server\storage\ville_3_demo49\environment"
#
#     for fname in os.listdir(move_dir):
#         name = os.path.splitext(fname)[0]
#         try:
#             file_num = int(name)
#             if file_num > 1030:
#                 full_path = os.path.join(move_dir, fname)
#                 os.remove(full_path)
#                 print(f"deleted: {full_path}")
#         except Exception as err:
#             print(err)


