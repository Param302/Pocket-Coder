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
        """Strips markdown formatting to leave only raw, executable Python."""
        match = re.search(r"```python\n(.*?)\n```", text, re.DOTALL)
        if not match:
            match = re.search(r"```\n(.*?)\n```", text, re.DOTALL)
        return match.group(1).strip() if match else text.strip()

    @cell_magic
    def solve(self, line, cell):
        if not HAS_OLLAMA:
            print("❌ EdgeCoder Disabled: The 'ollama' package is not installed in this kernel.")
            return

        print("⚙️ Querying local 1.2B LFM model on RTX 3050...")
        
        try:
            # Synchronous call to Ollama's local REST API
            response = ollama.chat(
                model='agentic-coder', 
                messages=[
                    {
                        "role": "system", 
                        "content": "You are an expert Python data scientist inside a Jupyter Notebook. Output ONLY working Python code inside ```python blocks. No explanations. No chatter."
                    },
                    {"role": "user", "content": cell}
                ]
            )
            
            raw_output = response['message']['content']
            clean_code = self.extract_code(raw_output)
            
            # Inject the generated code into the next cell
            self.shell.set_next_input(clean_code, replace=False)
            print("✅ Done! Code injected below.")
            
        except Exception as e:
            print(f"❌ Error communicating with local model: {e}")

def load_ipython_extension(ipython):
    ipython.register_magics(EdgeCoderMagic)