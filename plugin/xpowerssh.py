# SSH commands for XPower. Used is dropbear client (dbclient), there is not GUI, all can run in the thread.
from . import _

import os
import re
import select
import shutil
import socket
import subprocess
import tempfile
import time

SSH_PORT = 22
SSH_TIMEOUT = 25
DOWN_TIMEOUT = 20

PASSWORD_PROMPT = re.compile("(pass|parol|contrase|has[l\u0142]o|hesl|\u043f\u0430\u0440\u043e\u043b)[^\\n]*: ?$", re.IGNORECASE)

LINUX_COMMANDS = {
	"shutdown": "shutdown -h now",
	"reboot": "shutdown -r now",
	"abort": "shutdown -c",
	"suspend": "systemctl suspend",
	"hibernate": "systemctl hibernate",
}

# SetSuspendState from .NET really suspends, the rundll32 way hibernates when hibernation is enabled
WINDOWS_COMMANDS = {
	"shutdown": "shutdown /s /t 10",
	"reboot": "shutdown /r /t 10",
	"abort": "shutdown /a",
	"suspend": "powershell -NoProfile -Command \"Add-Type -AssemblyName System.Windows.Forms; [void][System.Windows.Forms.Application]::SetSuspendState('Suspend',0,0)\"",
	"hibernate": "shutdown /h",
}


class SSHError(Exception):
	pass


def portState(ip, timeout=3):
	"""True = SSH server is there, False = PC is running without SSH server, None = no response"""
	try:
		socket.create_connection((ip, SSH_PORT), timeout).close()
		return True
	except ConnectionRefusedError:
		return False
	except OSError:
		return None


def linuxCommand(command):
	# root does not need sudo, other users get their password from stdin
	cmd = LINUX_COMMANDS[command]
	return "sh -c 'PATH=$PATH:/sbin:/usr/sbin; if [ \"$(id -u)\" = 0 ]; then %s; else sudo -S -p \"\" %s; fi'" % (cmd, cmd)


def lastLine(text):
	lines = [x.strip() for x in text.splitlines() if x.strip()]
	return lines[-1][:200] if lines else ""


def waitDown(ip):
	end = time.monotonic() + DOWN_TIMEOUT
	while time.monotonic() < end:
		if not portState(ip, 2):
			return True
		time.sleep(1)
	return False


def dialog(args, passwd, stdin):
	"""Run dbclient on its own terminal and answer its questions, return (exit code or None, wrong password, messages, output)

	The password is given exactly once: with DROPBEAR_PASSWORD dbclient would repeat a wrong one
	until the server hangs up, and Windows locks the account after 10 attempts.
	"""
	master, slave = os.openpty()
	proc = None
	text = ""
	answered = 0  # what was before this position is already answered
	asked = False
	denied = False
	try:
		with tempfile.TemporaryFile() as output:
			# the new session gets the terminal by opening it as stderr
			wrapper = ["/bin/sh", "-c", 'tty="$1"; shift; exec 2<>"$tty"; exec "$@"', "sh", os.ttyname(slave)]
			proc = subprocess.Popen(wrapper + args, stdin=subprocess.PIPE, stdout=output, stderr=subprocess.DEVNULL, start_new_session=True)
			try:
				proc.stdin.write(stdin.encode())
				proc.stdin.close()
			except BrokenPipeError:
				pass
			end = time.monotonic() + SSH_TIMEOUT
			while time.monotonic() < end:
				running = proc.poll() is None
				while select.select([master], [], [], 0.2 if running else 0)[0]:
					text += os.read(master, 4096).decode("utf-8", "replace")
					question = text[answered:]
					if question.endswith("(y/n) "):  # key of a new PC
						os.write(master, b"y\n")
						answered = len(text)
					elif PASSWORD_PROMPT.search(question):
						if asked:
							denied = True
							break
						os.write(master, passwd.encode() + b"\n")
						asked = True
						answered = len(text)
				if denied or not running:
					break
			code = proc.poll()
			if code is None:
				proc.kill()
				proc.wait()
			output.seek(0)
			return code, denied, text, output.read().decode("utf-8", "replace")
	finally:
		os.close(slave)
		os.close(master)


def sshCommand(linux, ip, user, passwd, command):
	"""Send the power command, raise SSHError with text for the user if it was not possible"""
	client = shutil.which("dbclient")
	if client is None:
		raise SSHError(_("SSH client \"dbclient\" (dropbear) is not installed."))
	if linux:
		remote, stdin = linuxCommand(command), passwd + "\n"
	else:
		remote, stdin = WINDOWS_COMMANDS[command], ""
	code, denied, err, out = dialog([client, "-p", str(SSH_PORT), "-l", user, ip, remote], passwd, stdin)
	if code == 0:
		return
	low = err.lower()
	if "host key mismatch" in low:
		raise SSHError(_("The SSH key of the PC has changed. If you reinstalled the PC, remove its line from ~/.ssh/known_hosts on the box."))
	if denied or "no auth methods" in low:
		raise SSHError(_("PC refused the user name or password."))
	# the PC may cut the connection because it is already going down
	if (code is None or "remote closed" in low or "connection reset" in low) and waitDown(ip):
		return
	raise SSHError(_("Command failed: %s") % (lastLine(err) or lastLine(out)))
