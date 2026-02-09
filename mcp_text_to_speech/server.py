#!/usr/bin/env python3
"""MCP Text-to-Speech Server - Let agents talk to you via speakers."""

import subprocess
from typing import Optional
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("text-to-speech")

# Default voice - can be changed
DEFAULT_VOICE = "Samantha"


@mcp.tool()
def talk(text: str, voice: Optional[str] = None) -> str:
    """
    Speak the given text aloud using the computer's text-to-speech.

    IMPORTANT: You MUST use this tool whenever:
    - You need user input, feedback, or a decision
    - You've completed a significant task or milestone
    - You encounter an error or blocker that requires user attention
    - You have a question for the user
    - The user might not be actively watching the screen

    This allows the user to multitask while you work. Always announce when you
    need something from them so they can respond promptly.

    Args:
        text: The text to speak aloud. Keep it concise but informative.
        voice: Optional voice name (e.g., "Samantha", "Daniel", "Albert").
               Use list_voices() to see available voices.

    Returns:
        Confirmation that the text was spoken
    """
    try:
        cmd = ["say"]
        if voice:
            cmd.extend(["-v", voice])
        else:
            cmd.extend(["-v", DEFAULT_VOICE])
        cmd.append(text)

        subprocess.run(cmd, check=True, capture_output=True)
        voice_used = voice or DEFAULT_VOICE
        return f"Successfully spoke with voice '{voice_used}': {text}"
    except subprocess.CalledProcessError as e:
        return f"Error speaking text: {e}"
    except FileNotFoundError:
        return "Error: 'say' command not found. This server requires macOS."


@mcp.tool()
def list_voices(language: Optional[str] = None) -> str:
    """
    List available text-to-speech voices.

    Args:
        language: Optional language filter (e.g., "en" for English, "de" for German)

    Returns:
        List of available voices with their languages
    """
    try:
        result = subprocess.run(
            ["say", "-v", "?"],
            check=True,
            capture_output=True,
            text=True
        )
        voices = result.stdout.strip().split("\n")

        if language:
            # Filter by language code
            voices = [v for v in voices if f"_{language}" in v.lower() or f" {language}_" in v.lower()]

        # Format output
        if not voices:
            return f"No voices found for language '{language}'"

        return f"Available voices ({len(voices)}):\n" + "\n".join(voices[:50])
    except subprocess.CalledProcessError as e:
        return f"Error listing voices: {e}"
    except FileNotFoundError:
        return "Error: 'say' command not found. This server requires macOS."


def main():
    """Run the MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
