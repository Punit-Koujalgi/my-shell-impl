# My Shell 🐚

A feature-rich Unix shell implementation written in Python that provides core shell functionality with modern enhancements. This shell supports command execution, piping, redirection, history management, and intelligent autocompletion.

## Features ✨

### Core Shell Functionality
- **Interactive Command Line Interface**: Clean and intuitive prompt with readline support
- **Command Execution**: Execute both built-in commands and external programs
- **Pipes**: Chain multiple commands together using the `|` operator
- **Output Redirection**: Redirect stdout and stderr to files using `>` and `>>`
- **Tab Completion**: Intelligent autocompletion for commands and built-ins
- **Command History**: Navigate through command history with arrow keys

### Built-in Commands
- `cd <directory>` - Change current directory (supports `~` expansion)
- `echo <text>` - Display text to stdout
- `exit [code]` - Exit the shell with optional exit code
- `history [n] [-r|-w|-a file]` - Display or manage command history
- `pwd` - Print current working directory
- `type <command>` - Show information about command type (builtin vs external)

### Advanced Features
- **Quote Handling**: Proper parsing of single quotes, double quotes, and escape sequences
- **Environment Variable Support**: Respects `PATH`, `HISTFILE`, and debug variables
- **Error Handling**: Graceful error messages for invalid commands and file operations
- **Debug Mode**: Set `PRINT_TOKENS=1` and `PRINT_COMMANDS=1` for debugging tokenization and parsing
- **Background Process Support**: Built-in handling for process management and piping

## Installation & Setup 📦

### Prerequisites
- Python 3.12+
- pipenv (for dependency management)

### Installation
```bash
# Clone the repository
git clone <repository-url>
cd my_shell

# Install dependencies using pipenv
pipenv install

```

## Usage 🚀

### Running the Shell
```bash
# Using pipenv
pipenv run python3 -m app.main

```

### Basic Commands
```bash
$ pwd
/home/user/my_shell

$ echo "Hello, World!"
Hello, World!

$ ls -la
total 24
drwxr-xr-x  3 user user 4096 Nov  2 10:30 .
drwxr-xr-x 15 user user 4096 Nov  2 10:29 ..
-rw-r--r--  1 user user  156 Nov  2 10:30 README.md
```

### Directory Navigation
```bash
$ cd /tmp
$ pwd
/tmp

$ cd ~
$ pwd
/home/user

$ cd non-existent-dir
cd: non-existent-dir: No such file or directory
```

### Command History
```bash
$ history 5
    1  pwd
    2  echo "Hello, World!"
    3  ls -la
    4  cd /tmp
    5  history 5

# Save history to file
$ history -w my_history.txt

# Load history from file
$ history -r my_history.txt

# Append recent commands to file
$ history -a my_history.txt
```

### Command Information
```bash
$ type echo
echo is a shell builtin

$ type ls
ls is /usr/bin/ls

$ type nonexistent
nonexistent: not found
```

### Pipes and Redirection
```bash
# Basic piping
$ ls | grep README
README.md

# Chain multiple commands
$ cat file.txt | grep "pattern" | sort

# Output redirection (overwrite)
$ echo "Hello" > output.txt

# Output redirection (append)
$ echo "World" >> output.txt

# Stderr redirection
$ command_that_fails 2> error.log

# Both stdout and stderr
$ command > output.txt 2> error.txt
```

### Quote Handling
```bash
# Single quotes preserve everything literally
$ echo 'Hello $USER "quotes" \n'
Hello $USER "quotes" \n

# Double quotes allow escaping
$ echo "Hello \"World\" \n"
Hello "World" \n

# Mixed quotes
$ echo "It's a beautiful day"
It's a beautiful day

# Escape sequences in double quotes
$ echo "Line 1\nLine 2"
Line 1
Line 2
```

### Tab Completion
```bash
# Type partial command and press Tab
$ ec<TAB>
echo

# Shows multiple matches
$ gr<TAB>
grep    gresource

# Completes with space for single match
$ pw<TAB>
pwd 
```

### Debug Mode
```bash
# Enable token and command debugging
$ PRINT_TOKENS=1 PRINT_COMMANDS=1 ./your_program.sh
$ echo "hello world"
Token 0) TokenType.WORD : echo
Token 1) TokenType.WORD : "hello world"
Token 2) TokenType.EOF : 
Command 0) Command(arguments=['echo', 'hello world'], redir_stdout=None, redir_stderr=None)
hello world
```

## Architecture 🏗️

### Core Components
- **Scanner** (`scanner.py`): Lexical analysis and tokenization
- **Parser** (`parser.py`): Syntax analysis and command parsing
- **Command Executor** (`command.py`): Built-in and external command execution
- **Autocompleter** (`autocomplete.py`): Tab completion functionality
- **Shell** (`my_shell.py`): Main shell loop and coordination

### Token Types
- `WORD`: Command names, arguments, filenames
- `GREAT` (`>`): Output redirection
- `DGREAT` (`>>`): Append redirection
- `OR` (`|`): Pipe operator
- `IO_NUMBER`: File descriptor numbers (0, 1, 2)
- `EOF`: End of input

### Command Structure
Each parsed command contains:
- **Arguments**: List of command and its parameters
- **Stdout Redirection**: Optional file and mode for output
- **Stderr Redirection**: Optional file and mode for errors

## Examples 📖

### Complex Piping Example
```bash
$ ps aux | grep python | awk '{print $2}' | head -5
1234
5678
9012
3456
7890
```

### Advanced Redirection
```bash
# Redirect both stdout and stderr to different files
$ ./my_script.py > output.log 2> error.log

# Append stdout while overwriting stderr
$ ./my_script.py >> output.log 2> error.log
```

### History Management
```bash
# View last 10 commands
$ history 10

# Save current session to file
$ history -w ~/.my_shell_history

# Load previous session
$ history -r ~/.my_shell_history
```

## Future Enhancements 🚀

### Planned Features
- **Input Redirection**: Support for `<` operator to redirect stdin
- **Here Documents**: Support for `<<` heredoc syntax
- **Conditional Execution**: Support for `&&` and `||` operators
- **Background Jobs**: Support for `&` to run commands in background
- **Job Control**: `jobs`, `fg`, `bg` commands for process management
- **Variable Assignment**: Environment variable setting (`VAR=value`)
- **Variable Expansion**: Support for `$VAR` and `${VAR}` expansion
- **Glob Expansion**: Wildcard support (`*`, `?`, `[...]`)
- **Command Substitution**: Support for `$(command)` and backticks
- **Aliases**: User-defined command aliases
- **Functions**: User-defined shell functions
- **Script Execution**: Support for running shell script files
- **Configuration File**: `.myshellrc` for startup customization

### Advanced Features
- **Signal Handling**: Proper handling of Ctrl+C, Ctrl+Z, etc.
- **Process Groups**: Better job control and signal management
- **Readline Enhancements**: Custom key bindings and completion
- **Syntax Highlighting**: Real-time command syntax highlighting
- **Plugin System**: Extensible architecture for custom commands
- **Remote Execution**: SSH integration for remote command execution
- **Database Integration**: History storage in SQLite
- **Performance Monitoring**: Built-in profiling and timing commands

### Development Setup
```bash
# Enable debug mode for development
export PRINT_TOKENS=1
export PRINT_COMMANDS=1

# Run with pipenv
pipenv run python3 -m app.main
```
