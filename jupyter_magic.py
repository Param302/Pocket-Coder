from IPython.display import display, Markdown, clear_output
from IPython.core.magic import Magics, magics_class, cell_magic
import re

try:
    import ollama
    HAS_OLLAMA = True
except ImportError:
    HAS_OLLAMA = False

@magics_class
class EdgeCoderMagic(Magics):

    def extract_code(self, text):
        match = re.search(r"```python\n(.*?)\n```", text, re.DOTALL)
        if not match:
            match = re.search(r"```\n(.*?)\n```", text, re.DOTALL)
        return match.group(1).strip() if match else text.strip()

    @cell_magic
    def solve(self, line, cell):
        if not HAS_OLLAMA:
            print("EdgeCoder Disabled: The 'ollama' package is missing.")
            return

        print("Querying local 1.2B LFM model...\n")
        display_handle = display(Markdown("```python\n# Generating code...\n```"), display_id=True)
        
        full_response = ""
        
        try:
            stream = ollama.chat(
                model='agentic-coder', 
                messages=[
                    {
                        "role": "system", 
                        "content": "You are an expert Python data scientist inside a Jupyter Notebook. Output ONLY working Python code inside ```python blocks. No explanations. No chatter."
                    },
                    {"role": "user", "content": cell}
                ],
                stream=True 
            )
            
            for chunk in stream:
                token = chunk['message']['content']
                full_response += token
                
                display_handle.update(Markdown(f"```python\n{full_response}\n```"))
            
            clean_code = self.extract_code(full_response)
            self.shell.set_next_input(clean_code, replace=False)
            
            clear_output()
            print("Generation completed! Code injected below.")
            
        except Exception as e:
            clear_output()
            print(f"Error communicating with local model: {e}")

def load_ipython_extension(ipython):
    ipython.register_magics(EdgeCoderMagic)