import os
import readline
import shutil
import subprocess
import sys
from contextlib import ExitStack, redirect_stderr, redirect_stdout

from .parser import Command

BUILTINS = set(["cd", "echo", "exit", "history", "pwd", "type"])


def execute_commands(commands: list[Command]) -> None:
    if not commands:
        return
    elif len(commands) == 1:
        execute_command(commands[0])
        return

    '''
    created: w1 r1     w2 r2     w3 r3
             cmd1  |   cmd2  |   cmd3
    used:       w1   r1   w2   r2   w3   r3

    w3, r3 only remain open in parent process

    Rule: In Unix pipes: Each file descriptor of a pipe should be open
            in exactly one process for proper EOF signaling and resource management.
    
    '''

    rfd, wfd, prev_rfd = -1, -1, -1
    for i, command in enumerate(commands):
        if i < len(commands) - 1:
            rfd, wfd = os.pipe()

        if os.fork() == 0:
            if i > 0:
                os.dup2(prev_rfd, 0)
                os.close(prev_rfd)

            if i < len(commands) - 1:
                os.dup2(wfd, 1)
                os.close(wfd)

            execute_command(command)
            sys.exit(0)

        if i > 0:
            os.close(prev_rfd)

        if i < len(commands) - 1:
            os.close(wfd)

        prev_rfd = rfd

    for i in range(len(commands)):
        os.wait()

def execute_command(command: Command) -> None:
    with ExitStack() as stack:
        if command.redir_stdout is not None:
            f = open(*command.redir_stdout)
            stack.enter_context(f)
            stack.enter_context(redirect_stdout(f))

        if command.redir_stderr is not None:
            f = open(*command.redir_stderr)
            stack.enter_context(f)
            stack.enter_context(redirect_stderr(f))

        _execute(command.arguments)


def _execute(arguments: list[str]) -> None:
    match (command_name := arguments[0]):
        case "cd":
            _execute_cd(arguments)
        case "echo":
            _execute_echo(arguments)
        case "exit":
            _execute_exit(arguments)
        case "history":
            _execute_history(arguments)
        case "pwd":
            _execute_pwd(arguments)
        case "type":
            _execute_type(arguments)
        case _:
            try:
                subprocess.run(arguments, stdout=sys.stdout, stderr=sys.stderr)
            except FileNotFoundError:
                sys.stderr.write(f"{command_name}: command not found\n")



def _execute_cd(arguments: list[str]) -> None:
    destination = os.path.expanduser(arguments[1])
    try:
        os.chdir(destination)
    except FileNotFoundError:
        sys.stderr.write(f"cd: {destination}: No such file or directory\n")


def _execute_echo(arguments: list[str]) -> None:
    sys.stdout.write(" ".join(arguments[1:]) + "\n")


def _execute_exit(arguments: list[str]) -> None:
    sys.exit(0) if len(arguments) == 1 else sys.exit(int(arguments[1]))


_last_append_nitems = 0

def _execute_history(arguments: list[str]) -> None:
    nitems = readline.get_current_history_length()

    if len(arguments) == 3:
        histfile = arguments[2]
        match arguments[1]:
            case "-r":
                readline.read_history_file(histfile)
            case "-w":
                readline.write_history_file(histfile)
            case "-a":
                global _last_append_nitems
                readline.append_history_file(nitems - _last_append_nitems, histfile)
                _last_append_nitems = nitems
        return

    n = int(arguments[1]) if len(arguments) > 1 else nitems
    for i in range(nitems + 1 - n, nitems + 1):
        line = readline.get_history_item(i)
        sys.stdout.write(f"{i:>5}  {line}\n")


def _execute_pwd(arguments: list[str]) -> None:
    sys.stdout.write(os.getcwd() + "\n")


def _execute_type(arguments: list[str]) -> None:
    for command_name in arguments[1:]:
        if command_name in BUILTINS:
            sys.stdout.write(f"{command_name} is a shell builtin\n")
        elif (path := shutil.which(command_name)) is not None:
            sys.stdout.write(f"{command_name} is {path}\n")
        else:
            sys.stdout.write(f"{command_name}: not found\n")




'''
Some Notes on Pipes and Redirection:
-----------------------------------

In both Unix shells (bash, zsh, etc.) and this custom shell:


ls > output.txt | grep something
Result: no output appears on terminal

ls output goes to output.txt (due to redirection)
grep receives empty input through the pipe
grep waits for input, then exits when pipe closes
No output appears on terminal
Why This Happens
This is standard shell behavior because:

Redirection is processed first during command setup
Pipe setup happens after redirection is already configured
The > redirection overrides the pipe connection
File redirection has higher precedence than pipes

--------------------------------

What is os.dup2()?
os.dup2(oldfd, newfd) duplicates a file descriptor, making newfd point to the same file/pipe/socket that oldfd points to. It's used for redirection in Unix systems.

Key Concepts
File Descriptor 0: stdin (standard input)
File Descriptor 1: stdout (standard output)
File Descriptor 2: stderr (standard error)

Ex:

import os

# Create a pipe
read_fd, write_fd = os.pipe()

# Fork a child process
if os.fork() == 0:  # Child process
    # Redirect stdout (fd 1) to write end of pipe
    os.dup2(write_fd, 1)
    os.close(write_fd)  # Close original fd
    
    print("Hello from child!")  # This goes to pipe, not terminal
    os._exit(0)
    
else:  # Parent process
    os.close(write_fd)  # Close write end in parent
    
    # Read from pipe
    data = os.read(read_fd, 1024)
    print(f"Parent received: {data.decode()}")
    
    os.close(read_fd)
    os.wait()  # Wait for child

---------------------

What Actually Happens
Before dup2():
    write_fd (e.g., fd 4) → pipe write end
    fd 1 → terminal

After dup2(write_fd, 1):
    write_fd (fd 4) → pipe write end
    fd 1 → pipe write end (same pipe!)

Now both fd 1 and fd 4 point to the same pipe write end.

After os.close(write_fd):
    write_fd (fd 4) → CLOSED
    fd 1 → pipe write end (still open!)

Key Point: Reference Counting
Unix file descriptors work like reference counting:

The pipe write end has 2 references after dup2()
os.close(write_fd) removes 1 reference
The pipe write end remains open because fd 1 still references it


'''


