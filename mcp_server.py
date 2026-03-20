import sys

from mcp.server.fastmcp import FastMCP
import ollama
import re

mcp = FastMCP("PocketCoder")
"""MCP Server for PocketCoder - AI-powered Python code generation."""


def log_it(message):
    """Safely prints to the terminal without breaking the MCP JSON-RPC protocol."""
    print(f"[MCP LOG] {message}", file=sys.stderr, flush=True)


def extract_code(text):
    """Utility to pull Python code from markdown blocks."""
    match = re.search(r"```python\n(.*?)\n```", text, re.DOTALL)
    return match.group(1) if match else text


@mcp.tool()
def generate_python_code(prompt: str) -> str:
    """Generate Python code from natural language using PocketCoder AI model.

    Args:
        prompt: Natural language description of desired Python code

    Returns:
        Executable Python code as a string
    """

    log_it(f"Received prompt: {prompt}")
    response = ollama.chat(
        model='param302/pocket-coder',
        messages=[
            {"role": "system", "content": "You are an expert Python engineer. Output only working Python code inside markdown blocks."},
            {"role": "user", "content": prompt}
        ]
    )

    raw_output = response.message.content
    log_it(f"Generated code: {raw_output}")
    return extract_code(raw_output)


if __name__ == "__main__":
    print("Ollama MCP Server Running. Waiting for requests...")
    mcp.run(transport="stdio")
