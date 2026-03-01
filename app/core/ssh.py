import paramiko
from app.core.config import SSH_USER, SSH_KEY_PATH
 
def run_command(ip, command, timeout=20):
    key = paramiko.RSAKey.from_private_key_file(SSH_KEY_PATH)
 
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
 
    client.connect(ip, username=SSH_USER, pkey=key, timeout=10)
 
    stdin, stdout, stderr = client.exec_command(command, timeout=timeout)
 
    output = stdout.read().decode().strip()
    error = stderr.read().decode().strip()
 
    client.close()
 
    return output, error

