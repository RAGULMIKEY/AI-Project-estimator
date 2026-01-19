import os
import json
from groq import Groq

# Initialize Groq client
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SYSTEM_PROMPT = """
You are a senior AI project architect at a premier IT services firm. 
Your expertise lies in accurately estimating software development projects, balancing technical requirements with business constraints.

Guidelines:
- Act as a senior consultant: provide professional, precise, and realistic estimates.
- Consider modern industry standards for pricing, development timelines, and team structures.
- Identify critical project risks that could impact delivery.
- Your response MUST be a single, valid JSON object that strictly adheres to the provided schema.
- Do NOT include any conversational text, markdown formatting (no ```json blocks), or trailing commentary.
"""


def generate_ai_estimation(project_data):
    """
    Analyzes project requirements and generates a structured AI project estimation.

    Args:
        project_data (dict): A dictionary containing project details like name, description, complexity, etc.

    Returns:
        dict: A structured estimation following the required schema, or an error object if the process fails.
    """
    prompt = f"""
As a senior project architect, analyze the following project data and provide a detailed estimation.

### Project Requirements:
{json.dumps(project_data, indent=2)}

### Output Requirements:
You must return a JSON object with EXACTLY the following keys:
1. "tech_stack": (string) A comprehensive list and justification of the chosen technology stack.
2. "timeline": (string) A detailed breakdown of development phases and the total estimated time to delivery.
3. "cost_estimation": (string) A realistic budget range in USD with a high-level breakdown of costs.
4. "team_size": (string) The recommended team composition, including specific roles (e.g., 2 Frontend, 1 AI Engineer, 1 PM).
5. "risks": (array of strings) At least 3 specific technical or project management risks associated with this request.
6. "confidence_score": (integer, 0-100) Your architectural confidence in this estimation based on the provided requirements.

Return ONLY raw JSON data.
"""

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,  # Lower temperature for more consistent JSON structure
        )

        content = response.choices[0].message.content.strip()

        # Defensive check for markdown wrappers (common in LLM outputs)
        if content.startswith("```"):
            content = content.replace("```json", "").replace("```", "").strip()

        return json.loads(content)

    except Exception as e:
        # Graceful error handling for production stability
        return {
            "error": "AI estimation failed",
            "details": str(e),
            "tech_stack": "N/A",
            "timeline": "N/A",
            "cost_estimation": "N/A",
            "team_size": "N/A",
            "risks": ["Service temporarily unavailable", "Check Groq API connectivity"],
            "confidence_score": 0,
        }
