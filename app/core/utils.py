import re
 
def extract_ip(text):
    if not isinstance(text, str):
        return None
    match = re.search(r"\d+\.\d+\.\d+\.\d+", text)
    return match.group(0) if match else None

