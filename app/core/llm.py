import requests
import json
 
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3"
 
 
def generate_plan(ticket_text):
 
    prompt = f"""
You are a Linux remediation AI.
 
Return ONLY valid JSON.
No markdown.
No explanation.
 
Schema:
 
{{
  "intent": "service | cpu | memory",
  "steps": [
    {{
      "name": "step_name",
      "command": "bash command"
    }}
  ],
  "threshold": number_if_applicable,
  "success_condition": "value < threshold OR output == active"
}}
 
Rules:
 
Service stopped:
- Use ONLY: systemctl is-active <service_name> for checking
- Restart using: sudo systemctl restart <service_name>
- Verify again using: systemctl is-active <service_name>
- Success condition must be exactly: output == active
- Do NOT use systemctl status

High CPU:
- Check CPU usage
- If above threshold collect top 5 processes
- Success condition: value < 1
 
High memory:
- Check memory usage
- Cleanup if above threshold
- Recheck
- Success condition: value < 1
 
Ticket:
{ticket_text}
"""
 
    response = requests.post(
        OLLAMA_URL,
        json={"model": MODEL, "prompt": prompt, "stream": False}
    )
 
    raw = response.json()["response"].strip()
 
    # Remove markdown if LLM adds it
    if raw.startswith("```"):
        raw = raw.split("```")[1]
 
    try:
        return json.loads(raw)
    except:
        print("Invalid LLM JSON:", raw)
        return {"intent": "manual"}
