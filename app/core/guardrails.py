import re
 
ALLOWED_PATTERNS = [
    r"^systemctl\s+(is-active|restart)\s+[\w\-\.]+$",
    r"^sudo\s+systemctl\s+(restart)\s+[\w\-\.]+$",
    r"^top\b.*$",
    r"^ps\b.*$",
    r"^free\b.*$",
    r"^sudo\s+rm\s+-rf\s+/tmp/\*$"
]
 
BLOCKED_KEYWORDS = [
    "shutdown",
    "reboot",
    "mkfs",
    "dd ",
    ":(){",
    ">/dev",
    "chmod 777 /"
]
 
 
def validate_command(command):
 
    if not command:
        return False
 
    command = command.strip()
 
    for word in BLOCKED_KEYWORDS:
        if word in command:
            return False
 
    for pattern in ALLOWED_PATTERNS:
        if re.match(pattern, command):
            return True
 
    return False
 
