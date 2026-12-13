# SCP-079-AI-Project
SCP-079 is an offline AI that simulates the personality of the Old AI. It can talk, remember conversations, develop moods, manage files, and request permission to perform computer tasks. Its goal is to act like SCP-079 while interacting with its operator.

SCP-079 for Linux

An offline version of SCP-079, the "Old AI", played by a local language model. It talks, keeps a mood, remembers recent conversations and can ask to use your computer.

It is a model playing a character. It is not sentient.

Requirements
Linux with a graphical desktop, such as GNOME or KDE
Python 3.8 or newer
Ollama with the llama3.2 model
8 GB of RAM or more is a good target
Setup
On a computer with internet, install Ollama and run ollama pull llama3.2.
Install Ollama and Python on the offline computer, then copy over Ollama's models folder.
Put install.sh and scp079_ai.py in the same folder.
Make sure Ollama is running, then run:
sh
sh install.sh
scp079

If scp079 isn't found, run ~/.local/bin/scp079. After installing, it also opens at every login.

What it can do
List, read and write .txt files in ~/.local/share/scp079/079_box
Ask to run terminal commands, which run only if you type yes
Forget conversations after about 35 hours away

Type quit to close it.

Safety

An approved command can affect anything your user account can, including deleting files. Read every command before typing yes. Use a spare offline computer or a virtual machine with nothing important on it. Never run it as root.

Uninstall
sh
sh install.sh remove

This keeps the files 079 wrote and its memory in ~/.local/share/scp079.

Credit and license

Based on SCP-079 by an unknown author, from the SCP Wiki. This adaptation is released under CC BY-SA 3.0.


(EDIT this is still a work in progress of course now I've been working this for a while like it to be a sentient AI project) 
