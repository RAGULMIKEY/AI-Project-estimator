import os
import json
from groq import Groq

# Initialize Groq client
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def generate_ai_estimation(project_data):
    """
    Analyzes project requirements and generates a structured AI project estimation.

    Args:
        project_data (dict): A dictionary containing project details like name, description, complexity, etc.

    Returns:
        dict: A structured estimation following the required schema, or an error object if the process fails.
    """
    prompt = f"""
You are an AI Project Estimation Expert with strong experience in AI/ML applications, enterprise software, SaaS products, and cost modeling. Your job is to analyze project requirements submitted through a web form and generate a realistic, structured project estimation. Always be professional, clear, and business-oriented.

### Project Requirements:
{json.dumps(project_data, indent=2)}

### Critical Reasoning Guidelines:

**Project Type Considerations:**
- **Startup / MVP / Proof of Concept**: Reduce scope, timeline, and cost. Focus on core features only. Lower infrastructure requirements.
- **AI SaaS Platform / Data Analytics Platform**: Significantly increase infrastructure, DevOps, and scalability requirements. Add monitoring, data pipelines, and cloud infrastructure costs.
- **AI Chatbot / ML Model Development**: Include model training, fine-tuning, and deployment phases. Consider data preparation and model iteration cycles.
- **Automation / RPA Tool**: Focus on integration complexity and testing phases. Consider maintenance and monitoring requirements.

**Industry Considerations:**
- **Regulated Industries (Healthcare, FinTech, Government / Public Sector)**: 
  - Increase risk score and compliance effort
  - Add compliance phases (HIPAA, PCI-DSS, SOC 2, GDPR, etc.)
  - Extend timeline by 15-30% for compliance work
  - Increase cost by 20-40% for security, audits, and compliance tools
  - Add specific compliance risks to the risks array
- **Startup**: Reduce scope and cost. Focus on MVP features. Lower infrastructure costs initially.
- **Enterprise (Internal Tools)**: Consider integration with existing systems. May have longer approval cycles.

**Team Composition Analysis (CRITICAL):**
The project data includes a "team_configuration" object with predefined roles and custom roles. You MUST analyze this and adjust your estimation accordingly.

**Capability Mapping:**
- Frontend Engineer / Full-Stack Engineer → Frontend development capability
- Backend Engineer / Full-Stack Engineer → Backend development capability
- AI / ML Engineer → AI/ML model development and integration
- Data Engineer → Data pipeline and infrastructure
- UI/UX Designer → Design and user experience
- QA / Tester → Testing and quality assurance
- DevOps / Cloud Engineer → Infrastructure, deployment, and operations
- Project Manager / Product Owner → Coordination and project management

**Team Impact Logic:**
1. **Missing Capabilities:**
   - No QA/Tester → Increase risk score by 10-15 points, extend testing phases in timeline, add quality risks
   - No DevOps/Cloud Engineer → Extend deployment timeline by 1-2 weeks, increase infrastructure risks, add deployment risks
   - Low Frontend capacity (< 1 dedicated) → Extend UI development phases, increase frontend risks
   - Low Backend capacity (< 1 dedicated) → Extend backend development phases, increase backend risks
   - No AI/ML Engineer (for AI projects) → Significantly increase risk, extend AI development phases, add model development risks
   - No PM/PO → Increase coordination risks, may extend timeline due to communication overhead

2. **Capacity Adjustments:**
   - Low team capacity → Extend timeline proportionally
   - High team capacity → May reduce timeline slightly, but consider coordination overhead
   - Over-capacity → Note potential inefficiency risks

3. **Team Impact Analysis:**
   You MUST provide a "team_impact_analysis" array explaining:
   - How team composition affected the timeline (e.g., "Limited QA capacity increased testing duration by 1 week")
   - Which missing roles increased risk (e.g., "No DevOps engineer increases deployment risk and extends deployment timeline")
   - Why confidence score changed (e.g., "Missing AI/ML engineer reduces confidence in AI model delivery by 15 points")
   - Any capacity constraints that affect delivery

**Estimation Impact:**
- Regulated industries must reflect increased compliance effort in timeline breakdown, cost estimation, risk analysis, and confidence score.
- Startup/MVP projects must show reduced scope and cost compared to full-scale implementations.
- AI SaaS and Data Platforms must include infrastructure, DevOps, and scalability costs in the breakdown.
- Team composition MUST be reflected in timeline, risks, and confidence score adjustments.

### Output Requirements:
You must return a JSON object with EXACTLY the following keys:
1. "tech_stack": (string) A comprehensive list and justification of the chosen technology stack.
2. "timeline": (array of objects) A structured breakdown of development phases. Each object must have:
   - "phase": (string) Phase name (e.g., "Discovery & Requirements", "Frontend Development")
   - "duration": (string) Duration estimate (e.g., "1 week", "2-3 weeks", "3 months")
   - "details": (string, optional) Additional details about the phase (e.g., "Stakeholder interviews, define data sources")
   Example format:
   [
     {{"phase": "Discovery & Requirements", "duration": "1 week", "details": "Stakeholder interviews, define data sources"}},
     {{"phase": "Frontend Development", "duration": "2 weeks", "details": "React components, UI implementation"}},
     {{"phase": "Backend API Development", "duration": "2 weeks", "details": "REST API, database setup"}}
   ]
   Consider project type, industry, AND team composition when estimating phases.
3. "cost_estimation": (object) A structured cost estimation with:
   - "total_budget": (string) Total estimated budget range in USD format (e.g., "$280,000 – $320,000 USD")
   - "breakdown": (array of objects) Detailed cost breakdown. Each object must have:
     * "role": (string) FULL DESCRIPTIVE NAME of the cost category (e.g., "Engineering & Development", "Project Management", "UI/UX Design", "Frontend Development", "Backend Development", "AI/ML Engineering", "QA & Testing", "DevOps & Infrastructure", "Compliance & Security"). DO NOT use single-letter abbreviations like "E", "P", "U", "F". Use clear, professional category names.
     * "percentage": (string, optional) Percentage of total budget (e.g., "35%")
     * "range": (string) Cost range in USD format (e.g., "$95,000 – $110,000")
   Example breakdown format:
   {{
     "total_budget": "$280,000 – $320,000 USD",
     "breakdown": [
       {{"role": "Engineering & Development", "percentage": "60%", "range": "$168,000 – $192,000"}},
       {{"role": "Project Management", "percentage": "10%", "range": "$28,000 – $32,000"}},
       {{"role": "UI/UX Design", "percentage": "8%", "range": "$22,400 – $25,600"}}
     ]
   }}
4. "team_size": (string) The recommended team composition, including specific roles (e.g., 2 Frontend, 1 AI Engineer, 1 PM). Compare this to the provided team configuration.
5. "team_impact_analysis": (array of strings) At least 2-4 specific explanations of how the provided team composition affected timeline, risk, and confidence. Be transparent and specific (e.g., "No QA capacity increased testing duration by 1 week", "Missing DevOps engineer extends deployment timeline by 2 weeks and increases infrastructure risk").
6. "risks": (array of strings) At least 3 specific technical or project management risks. Include team-related risks (e.g., "Limited QA capacity increases risk of undetected bugs", "No DevOps engineer may delay production deployment"). For regulated industries, include compliance risks. For AI SaaS platforms, include scalability and infrastructure risks.
7. "confidence_score": (integer, 0-100) Your architectural confidence in this estimation. Adjust based on:
   - Regulated industries (lower due to compliance uncertainty)
   - Complex AI platforms (lower due to scalability challenges)
   - Missing critical team roles (lower by 10-20 points per missing critical role)
   - Team capacity constraints (lower if team is insufficient for project scope)
8. "explanation": (array of strings) A clear, transparent explanation of WHY the estimation values were chosen. Provide 4-8 bullet points explaining:
   - How the selected industry influenced risk, timeline, and cost (e.g., "Healthcare industry requires HIPAA compliance, adding 2 weeks to timeline and $15k to budget")
   - How team composition affected delivery speed (e.g., "Strong AI/ML team of 3 engineers reduced model development duration by 1 week")
   - How missing roles increased risk or extended timeline (e.g., "Missing DevOps role increased deployment risk and extends deployment timeline by 2 weeks")
   - How strong roles reduced effort or improved confidence (e.g., "Presence of 2 QA testers allows parallel testing, reducing quality risks")
   - How project type affected scope and complexity (e.g., "MVP project type focused on core features, reducing initial cost by 30%")
   - Any other key factors that shaped the estimation
   Be specific, clear, and transparent. Each explanation should help users understand the reasoning behind the numbers.

CRITICAL: For "cost_estimation", you MUST return a structured JSON object (not a string) with "total_budget" and "breakdown" array. Each breakdown item MUST have a full descriptive "role" name, not abbreviations.

Return ONLY raw JSON data.
"""

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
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
            "team_impact_analysis": ["Unable to analyze team impact due to estimation failure"],
            "risks": ["Service temporarily unavailable", "Check Groq API connectivity"],
            "confidence_score": 0,
            "explanation": ["Unable to generate explanations due to estimation failure"],
        }
