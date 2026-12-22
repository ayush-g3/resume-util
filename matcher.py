import time
from pathlib import Path
from groq import Groq
import json
from models import *
from read_util import *
from prompts import JD_prompt, Resume_prompt, Final_Score_prompt

my_api_key = ""

if not my_api_key:
    raise ValueError("API key kaha hai bhai")

client=Groq(api_key=my_api_key)
model = "qwen/qwen3.8-27b"

# read the JD file
job_description = read_jd(Path("jds/jd1.txt"))

# get schema of JobD class
jobd_schema = JobD.model_json_schema()

def LLM_call_parse_JD():
    # call the LLM to parse JD
    message_system={
        "role" : "system",
        "content" : JD_prompt.get_system_prompt(jobd_schema)
    }

    message_user={
        "role" : "user",
        "content" : JD_prompt.get_user_prompt(job_description)
    }

    response_format={
        "type" : "json_object"
    }

    messages=[message_system, message_user]

    response=client.chat.completions.create(model=model, messages=messages, response_format=response_format)

    parsed_jd_json = response.choices[0].message.content

    return parsed_jd_json


parsed_jd_json = LLM_call_parse_JD()

parsed_jd_dict = json.loads(parsed_jd_json)

print(json.dumps(parsed_jd_dict, indent=2))


parsed_jd_obj = JobD(**parsed_jd_dict)



def LLM_call_final_score(parsed_jd_obj, parsed_resume_obj):
    # call the LLM to calcualte score by comparing JD and Resume
    match_schema = MatchResult.model_json_schema()
    message={
        "role": "user",
        "content" : Final_Score_prompt.get_user_prompt(parsed_jd_obj, parsed_resume_obj, match_schema)
    }
    messages=[message]
    response_format={
        "type": "json_object"
    }
    response = client.chat.completions.create(model=model, messages=messages, response_format=response_format)
    match_result_dict = json.loads(response.choices[0].message.content)
    match_result_obj = MatchResult(**match_result_dict)
    return match_result_obj


def LLM_call_parse_resume(resume_text):
    # call the LLM to parse Resume
    resume_schema = Resume.model_json_schema()
    message_system={
        "role" : "system",
        "content" : Resume_prompt.get_system_prompt(resume_schema)
    }
    message_user={
        "role" : "user",
        "content" : Resume_prompt.get_user_prompt(resume_text)
    }
    messages=[message_system, message_user]
    response_format={
        "type": "json_object"
    }
    
    response=client.chat.completions.create(model=model, messages=messages, response_format=response_format)
    parsed_resume_json = response.choices[0].message.content
    parsed_resume_dict = json.loads(parsed_resume_json)
    parsed_resume_obj = Resume(**parsed_resume_dict)
    return parsed_resume_obj



# iterate over all the resumes
resume_folder = Path("resumes")
all_results=[]
for file_path in resume_folder.iterdir():
    if file_path.suffix.lower() not in [".pdf", ".docx"]:
        continue

    print("\nProcessing:", file_path.name)
    
    resume_text = read_resume(file_path)
    
    parsed_resume_obj = LLM_call_parse_resume(resume_text) # llm call1

    time.sleep(5)

    match_result_obj = LLM_call_final_score(parsed_jd_obj, parsed_resume_obj) #llm caLL2
    
    time.sleep(5)

    
    all_results.append({
        "name": parsed_resume_obj.name,
        "score": match_result_obj.score,
        "details": match_result_obj.details,
        "parsed_resume": parsed_resume_obj
    })


for candidate in all_results:
  print(candidate["name"],"-",candidate["score"],"%")

  print(json.dumps(candidate["details"], indent=2))

# all_results.sort(
#     key=lambda candidate: candidate["score"],
#     reverse=True
# )

# top_2 = all_results[:2]
# worst_2 = all_results[-2:]


# print("TOP 2 CANDIDATES")
# for candidate in top_2:

#     print(
#         candidate["name"],
#         "-",
#         candidate["score"],
#         "%"
#     )

#     print(candidate["details"])

# print("LOWEST 2 CANDIDATES")
# for candidate in worst_2:

#     print(
#         candidate["name"],
#         "-",
#         candidate["score"],
#         "%"
#     )
#     print(candidate["details"])