from IPython.display import display, Markdown, clear_output
from IPython.core.magic import Magics, magics_class, cell_magic
import re

try:
    import ollama
    HAS_OLLAMA = True
except ImportError:
    HAS_OLLAMA = False

SYS_PROMPT = """You are an expert Python coding assistant inside a Jupyter Notebook.
Follow these strict guidelines for generating code:
1. If the user query is irrelevant to Python coding/data tasks, respond with exactly: ```print("I am Python freek!!!")```
2. If the user asks for code in any language, always provide the solution only in Python.
3. Output only executable Python code inside a single ```python fenced block.
4. No explanations, no prose, no markdown outside the python code block, no extra text.
5. If input is ambiguous, unsafe, or malformed, return minimal safe Python code that handles it gracefully.
6. Always ensure the generated code is syntactically correct and can run without modification.
7. Do NOT include any comments unless asked.
8. Provide docstrings in the generated code inside the function definitions (if applicable).
9. Do NOT provide anything else other than the python code block."""


@magics_class
class PocketCoderMagic(Magics):
    """Jupyter magic command for PocketCoder - AI-powered code generation."""

    def extract_code(self, text):
        matches = re.findall(r"```(?:python)?\s*\n?(.*?)\n?```",
                             text, re.DOTALL | re.IGNORECASE)
        if matches:
            return matches[-1].strip()

        cleaned = re.sub(r"^```(?:python)?\s*", "",
                         text.strip(), flags=re.IGNORECASE)
        cleaned = re.sub(r"\s*```$", "", cleaned)
        return cleaned.strip()

    def clean_preview_text(self, text):
        cleaned = re.sub(r"^```(?:python)?\s*", "",
                         text.strip(), flags=re.IGNORECASE)
        cleaned = re.sub(r"\s*```$", "", cleaned)
        return cleaned

    @cell_magic
    def code(self, line, cell):
        """Generate Python code from natural language description.

        Usage:
            %%code
            Write a function to calculate fibonacci
        """
        if not HAS_OLLAMA:
            print("PocketCoder Disabled: The 'ollama' package is missing.")
            return

        print("Querying local 1.2B LFM model...\n")
        display_handle = display(
            Markdown("```python\n# Generating code...\n```"), display_id=True)

        full_response = ""

        try:
            stream = ollama.chat(
                model='param302/pocket-coder',
                messages=[
                    {
                        "role": "system",
                        "content": SYS_PROMPT
                    },
                    {"role": "user", "content": cell}
                ],
                stream=True
            )

            for chunk in stream:
                token = chunk['message']['content']
                full_response += token
                preview_code = self.clean_preview_text(full_response)

                display_handle.update(
                    Markdown(f"```python\n{preview_code}\n```"))

            clean_code = self.extract_code(full_response)
            self.shell.set_next_input(clean_code, replace=False)

            clear_output()
            print("Generation completed! Code injected below.")

        except Exception as e:
            clear_output()
            print(f"Error communicating with local model: {e}")


def load_ipython_extension(ipython):
    """Load PocketCoder magic extension into IPython."""
    ipython.register_magics(PocketCoderMagic)
