def get_user_prompt(parsed_jd_obj, parsed_resume_obj, match_schema):
    prompt = f"""
    You are an HR recruiter.

    Compare the candidate's resume with the job description.

    JOB DESCRIPTION:
    {parsed_jd_obj.model_dump_json(indent=2)}

    CANDIDATE RESUME:
    {parsed_resume_obj.model_dump_json(indent=2)}
    Return JSON matching this schema:

    {match_schema}

    Give me:

    1. Candidate name
    2. Matching skills
    3. Missing important skills
    4. Whether experience requirement is met
    5. Overall match percentage from 0 to 100
    6. A short final verdict

    Keep the response concise and easy to read.
    """

    return prompt