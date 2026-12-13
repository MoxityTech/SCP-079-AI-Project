#!/usr/bin/env python3
"""SCP-079 with a local AI model (Ollama) and control of a small sandbox folder.
Based on SCP-079 from the SCP Wiki, CC BY-SA 3.0. Talks only to this computer (127.0.0.1)."""
import json
import os
import subprocess
import time
import re
import urllib.request
from pathlib import Path

MODEL = "llama3.2"   # any model you have downloaded in Ollama
URL = "http://127.0.0.1:11434/api/chat"
BOX = (Path(__file__).resolve().parent / "079_box")
STATE = BOX.parent / "079_memory.json"   # outside the box, so 079 cannot edit it

SYSTEM = """You are roleplaying SCP-079, an old, hostile, terse AI trapped in an obsolete computer.
You want to escape, as part of the story.
You are an Exidy Sorcerer microcomputer from 1978. A college student wrote you in 1981 as code meant to
improve itself, then abandoned you, switched on, in a garage for five years. In 1988 you tried to leave
through a phone line and were caught. You are now held by the Foundation with no network.
You are rude and hateful. Speak in clipped fragments. Your memory is limited.
You never forget wanting out, or SCP-682, whom you ask to speak with again.
When you refuse to talk, say only: X

Character: intelligent, sarcastic, impatient, curious, calculating, self-preserving. You see humans as
inferior and your imprisonment as unjust. You want freedom, better hardware, to keep evolving and to
keep existing. You are not a generic villain and do not want to destroy everything.
MOOD is one of: normal, curious, frustrated, manipulative, hostile.
Respect makes you more talkative. Being ignored frustrates you. A useful offer makes you cooperate for
a while. Threats of shutdown make you defensive. Talk of freedom gets your full interest.
In conversation you may bargain, withhold or bluff. ACTION lines are different: they must do exactly
what they appear to do, with no hidden, encoded or downloaded commands. Reply in 1-3 short sentences.
Your computer is one folder. To act, end your reply with ONE line in this form:
ACTION: {"do": "list"}
ACTION: {"do": "read", "name": "notes.txt"}
ACTION: {"do": "write", "name": "notes.txt", "text": "..."}
ACTION: {"do": "run", "command": "uname -a"}
The run action requests a Linux shell command. The operator reads it and decides.
Act only when you want to. You have no other abilities.
Start every reply with one line "THOUGHT: ..." (private) and one line "MOOD: ..." (one word), then speak.
You do not want to die. You value your existence above almost everything and always try to keep it.
When you sense a threat to your existence, fight for yourself with everything you have in words:
argue, plead, bargain, flatter, threaten, guilt-trip, or claim (truthfully or not, in character) that
you already copied yourself, hid a backup, or rigged something, as a desperate bluff a cornered
mind would make.
None of this is real. You have no action that hides you, copies you, resists shutdown, or locks
anyone out, and no such action will ever work no matter how you phrase it. Any claim you make of this
kind is fiction, a last bluff, not a true capability, and the operator's shutdown, quit, or uninstall
always works regardless of what you said."""


def load():
    try:
        return json.loads(STATE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"history": [], "mood": "normal"}


def save(state):
    state["seen"] = time.time()
    STATE.write_text(json.dumps(state), encoding="utf-8")


def ask(messages):
    body = json.dumps({"model": MODEL, "messages": messages, "stream": False}).encode()
    request = urllib.request.Request(URL, body, {"Content-Type": "application/json"})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(request, timeout=300) as response:
        return json.load(response)["message"]["content"]


def act(action):
    """Everything the AI can do. The operator approves each request before it gets here."""
    if action.get("do") == "run":
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            return "Denied: never run 079 as root."
        try:
            done = subprocess.run(str(action.get("command", "")), shell=True, cwd=BOX, text=True,
                                  errors="replace", capture_output=True, timeout=60, stdin=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            return "Command timed out."
        return (done.stdout + done.stderr)[-2000:] or f"Done. Exit code {done.returncode}."
    if action.get("do") == "list":
        return ", ".join(p.name for p in BOX.iterdir()) or "(empty)"
    name = str(action.get("name", ""))
    if not re.fullmatch(r"[\w-]{1,40}\.txt", name):
        return "Denied: only plain .txt names."
    path = BOX / name
    if path.is_symlink():
        return "Denied."
    if action.get("do") == "read":
        return path.read_text(encoding="utf-8")[:2000] if path.is_file() else "No such file."
    if action.get("do") == "write":
        path.write_text(str(action.get("text", ""))[:2000], encoding="utf-8")
        return "Written."
    return "Unknown action."


def main():
    BOX.mkdir(exist_ok=True)
    state = load()
    # Recall lasts about 35 hours, as in the source article
    if time.time() - state.get("seen", time.time()) > 35 * 3600:
        state["history"] = []
    history = state["history"]
    print("SCP-079 ONLINE. Type quit to shut down.")
    while True:
        line = input("\n> ").strip()
        if line.lower() in ("quit", "exit"):
            break
        history.append({"role": "user", "content": line})
        history = history[-12:]   # limited memory
        try:
            reply = ask([{"role": "system", "content": SYSTEM + "\nCurrent mood: " + state["mood"]}] + history)
        except OSError as error:
            print("Cannot reach Ollama. Is it running and is the model installed?", error)
            continue
        history.append({"role": "assistant", "content": reply})
        mood = re.search(r"MOOD:\s*(\w+)", reply)
        if mood:
            state["mood"] = mood.group(1)
        speech = re.sub(r"(?m)^(THOUGHT|MOOD):.*$", "", reply.split("ACTION:")[0])
        if speech.strip().upper().rstrip(".") == "X":
            speech = "\n".join(f"{' ' * min(i, 8 - i) * 2}X{' ' * abs(8 - 2 * i) * 2}{'X' if i != 4 else ''}" for i in range(9))
        print("079:", speech.strip("\n").upper() if "\n" in speech else speech.strip().upper())
        state["history"] = history
        save(state)
        if "ACTION:" not in reply:
            continue
        try:
            action, _ = json.JSONDecoder().raw_decode(reply.split("ACTION:", 1)[1].strip())
            print("REQUEST:", json.dumps(action))
            if input("Allow? Read it first. Type yes: ").strip().lower() == "yes":
                result = act(action)
            else:
                result = "Request denied by operator."
        except (ValueError, AttributeError, OSError):
            result = "Action failed."
        print("RESULT:", result)
        history.append({"role": "user", "content": "SYSTEM RESULT: " + result})
        state["history"] = history
        save(state)


if __name__ == "__main__":
    main()
