def get_system_prompt(resume_schema):
    system_prompt = f"""
        You are an expert resume parser.

        Extract information from the resume based on its meaning,
        not only based on exact section headings.

        Different resumes may use different headings.

        For example:
        - Experience
        - Professional Experience
        - Work History
        - Employment
        - Internships

        These may all contain relevant experience.

        Skills may also appear in the skills section, work experience,
        internships or projects.

        Return ONLY valid JSON matching this schema:

        {resume_schema}

        Important rules:

        1. Do not invent information.
        2. If a value is not available, return null.
        3. If a list has no information, return an empty list.
        4. Include internships inside experiences.
        5. Extract skills mentioned across the entire resume.
        """
    return system_prompt

def get_user_prompt(resume_text):
    user_prompt = f"""
    Parse the following resume:

    {resume_text}
    """
    return user_prompt