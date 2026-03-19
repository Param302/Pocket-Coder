import sys

from mcp.server.fastmcp import FastMCP
import ollama
import re

mcp = FastMCP("local-magic-auto-coder")

def log_it(message):
    """Safely prints to the terminal without breaking the MCP JSON-RPC protocol."""
    print(f"[MCP LOG] {message}", file=sys.stderr, flush=True)

def extract_code(text):
    """Utility to pull Python code from markdown blocks."""
    match = re.search(r"```python\n(.*?)\n```", text, re.DOTALL)
    return match.group(1) if match else text


@mcp.tool()
def generate_python_code(prompt: str) -> str:
    """Generates Python code based on a natural language prompt."""
    
    log_it(f"Received prompt: {prompt}")
    response = ollama.chat(
        model='agentic-coder', 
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