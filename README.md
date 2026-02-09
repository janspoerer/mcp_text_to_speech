# MCP Text-to-Speech

Let Claude Code and other agents talk to you so that you always know what needs to be done next. This is helpful when working with many agents in parallel.

## Installation

```bash
git clone https://github.com/YOUR_USERNAME/mcp_text_to_speech.git
cd mcp_text_to_speech
uv venv
source .venv/bin/activate
uv pip install -e .
```

## Usage

### Add to Claude Code

Add this to your `~/.mcp.json` file (create it if it doesn't exist):

```json
{
  "mcpServers": {
    "text-to-speech": {
      "command": "/absolute/path/to/mcp_text_to_speech/.venv/bin/python",
      "args": ["-m", "mcp_text_to_speech.server"]
    }
  }
}
```

Replace `/absolute/path/to/mcp_text_to_speech` with the actual path where you cloned the repository.

Then restart Claude Code for the changes to take effect.

### Available Tools

- **talk(text)**: Speaks the given text aloud using macOS text-to-speech

## Requirements

- macOS (uses the built-in `say` command) **or** Windows with WSL (see below)
- Python 3.10+

## Windows with WSL Configuration

WSL does not natively support audio devices, but you can use Windows PowerShell's text-to-speech capabilities from within WSL. Here are several approaches:

### Option 1: Modify the Server for Windows/WSL

To use this MCP server on Windows with WSL, you'll need to modify `mcp_text_to_speech/server.py` to call PowerShell instead of the macOS `say` command.

Replace the `talk` function's subprocess call with:

```python
import platform

def talk(text: str, voice: Optional[str] = None) -> str:
    # ... (docstring remains the same)
    try:
        if platform.system() == "Darwin":
            # macOS
            cmd = ["say"]
            if voice:
                cmd.extend(["-v", voice])
            else:
                cmd.extend(["-v", DEFAULT_VOICE])
            cmd.append(text)
            subprocess.run(cmd, check=True, capture_output=True)
        else:
            # Windows/WSL - use PowerShell
            escaped_text = text.replace('"', '\\"').replace("'", "''")
            ps_command = f"Add-Type -AssemblyName System.speech;(New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak('{escaped_text}')"
            subprocess.run(["powershell.exe", ps_command], check=True, capture_output=True)

        return f"Successfully spoke: {text}"
    except subprocess.CalledProcessError as e:
        return f"Error speaking text: {e}"
    except FileNotFoundError:
        return "Error: Speech command not found. Requires macOS 'say' or Windows PowerShell."
```

### Option 2: Use voice.exe (Windows Native)

[voice.exe](https://www.elifulkerson.com/projects/commandline-text-to-speech.php) is a lightweight Windows command-line text-to-speech utility.

1. Download from: `https://download.elifulkerson.com/files/voice/0.5/`
2. Place `voice.exe` somewhere in your PATH (e.g., `C:\Windows\System32`)
3. Modify the server to use:
   ```python
   subprocess.run(["voice.exe", text], check=True, capture_output=True)
   ```

**voice.exe options:**
- `-v X` - Set volume (0-100)
- `-r X` - Speech rate (-10 to 10)
- `-n "X"` - Select named voice
- `-l` - List available voices
- `-m` / `-f` - Use male/female voice

### Option 3: Direct PowerShell Command (Manual Testing)

To test text-to-speech from WSL without modifying the server:

```bash
powershell.exe 'Add-Type -AssemblyName System.speech;(New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak("Hello World")'
```

You can add a bash alias to `~/.bashrc`:

```bash
alias say='powershell.exe "Add-Type -AssemblyName System.speech;(New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak(\"$1\")"'
```

### Windows Voice Options

Windows includes built-in voices:
- **David** - Male voice
- **Zira** - Female voice

Additional voices can be installed via **Settings → Time & Language → Speech**.

### Limitations on Windows/WSL

- There is a few seconds of overhead when calling PowerShell from WSL
- The `SpeechSynthesizer` class is part of the .NET Framework and works with Windows PowerShell (not PowerShell Core 6+)
- Voice selection works differently than macOS - use the `-n` flag with voice.exe or modify the PowerShell command

## References

- [Text-to-Speech in WSL](https://medium.com/@aryamanreddi/how-to-use-text-to-speech-in-wsl-to-inform-you-when-a-job-has-finished-d9f878eff0f8)
- [PowerShell Text-to-Speech](https://powershellisfun.com/2022/09/16/text-to-speech-using-powershell/)
- [voice.exe Documentation](https://www.elifulkerson.com/projects/commandline-text-to-speech.php)
