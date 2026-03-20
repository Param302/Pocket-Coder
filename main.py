"""PocketCoder - AI-powered Python code generation example.

This script demonstrates using the PocketCoder model via Ollama
to generate Python code from natural language prompts.
"""

import ollama

prompt = "Write a Python function to generate shortest path using Djikstra's algorithm and A* algorithm with code example."

print(f"Prompt: {prompt}")
print("Generating response...")
response = ollama.chat(
    model='param302/pocket-coder',
    messages=[
        {"role": "system", "content": "You are an expert Python engineer. Output only working Python code inside markdown blocks."},
        {"role": "user", "content": prompt}
    ]
)
print("Response:")
print(response)
print("=" * 50)
print(response.message.content)
