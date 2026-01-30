import yaml
import os
import re
import requests
from bs4 import BeautifulSoup
import json

# RISC-V specification snippets.
snippets = {
    "Privileged Spec 19.3.1": """
    Caches organize copies of data into cache blocks, each of which represents a contiguous, 
    naturally aligned power-of-two (or NAPOT) range of memory locations. A cache block is 
    identified by any of the physical addresses corresponding to the underlying memory locations. 
    The capacity and organization of a cache and the size of a cache block are both 
    implementation-specific, and the execution environment provides software a means to discover 
    information about the caches and cache blocks in a system. In the initial set of CMO 
    extensions, the size of a cache block shall be uniform throughout the system.
    """,
    
    "Privileged Spec 2.1": """
    "Conventional" R/W accessibility of CSRs according to (address mapping)[https://docs.riscv.org/reference/isa/priv/priv-csrs.html#2-1-csr-address-mapping-conventions]
    The standard RISC-V ISA sets aside a 12-bit encoding space (csr[11:0]) for up to 4,096 CSRs. By convention, the upper 4 bits of the CSR address (csr[11:8]) are used to encode the read and write accessibility of the CSRs according to privilege level as shown in (Table 1)[https://docs.riscv.org/reference/isa/priv/priv-csrs.html#csrrwpriv]. The top two bits (csr[11:10]) indicate whether the register is read/write (00,01, or 10) or read-only (11). The next two bits (csr[9:8]) encode the lowest privilege level that can access the CSR.
    """
}

# Prompt for AI model to extract parameters.
prompt = """Extract parameters from the following RISC-V specification text.

Parameters are things marked as: "implementation-specific", "by convention", "optional", "may", "should".

Format your response as valid YAML starting with "parameters:" and listing each parameter.

Example:
parameters:
  - name: cache_size
    description: Size of the cache
    type: size
    constraints:
      - None specified

Specification:
{snippet}
"""

def extract_urls(text):
    """Extract URLs from markdown-style links."""
    pattern = r'\[([^\]]+)\]\(([^)]+)\)'
    matches = re.findall(pattern, text)
    return [url for _, url in matches]

def fetch_webpage_content(url):
    """Fetch and extract text content from a webpage, focusing on fragment section if present."""
    try:
        from urllib.parse import urlparse, unquote
        parsed = urlparse(url)
        fragment = unquote(parsed.fragment) if parsed.fragment else None
        
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        
        for script in soup(["script", "style"]):
            script.decompose()
        
        if fragment:
            target = soup.find(id=fragment)
            
            if target:
                text_parts = []
                text_parts.append(target.get_text())
                
                for sibling in target.find_next_siblings(limit=10):
                    if sibling.name in ['h1', 'h2', 'h3'] and sibling.get('id'):
                        break
                    text_parts.append(sibling.get_text())
                
                text = '\n'.join(text_parts)
                print(f"    ✓ Found section: #{fragment}")
            else:
                print(f"    ⚠ Section #{fragment} not found, using full page")
                text = soup.get_text()
        else:
            text = soup.get_text()
        
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = '\n'.join(chunk for chunk in chunks if chunk)
        
        return text[:8000]
    except Exception as e:
        print(f"  Warning: Could not fetch {url}: {e}")
        return None

def extract_parameters(snippet_text, include_links=False):
    """Extract parameters from a specification snippet using Ollama."""
    combined_text = snippet_text
    
    if include_links:
        urls = extract_urls(snippet_text)
        if urls:
            print(f"  Found {len(urls)} link(s), fetching...")
            for url in urls:
                print(f"    - {url}")
                content = fetch_webpage_content(url)
                if content:
                    combined_text += f"\n\n--- Content from {url} ---\n{content}"
    
    # Call Ollama API
    response = requests.post(
        'http://localhost:11434/api/generate',
        json={
            'model': 'llama3.2:1b',
            'prompt': prompt.format(snippet=combined_text),
            'stream': False,
            'options': {
                'temperature': 0.3,   # Moderate for better extraction
                'top_p': 0.8,         # Broader sampling
                'top_k': 40,          # More vocabulary
                'num_predict': 2000,  # Medium output
                'num_ctx': 2048,      # Standard context
                'repeat_penalty': 1.2,   # Stronger anti-repetition
            }
        }
    )
    
    result = response.json()['response']
    
    # Remove markdown code blocks if present
    text = result.strip()
    if text.startswith('```yaml'):
        text = text[7:]
    elif text.startswith('```'):
        text = text[3:]
    if text.endswith('```'):
        text = text[:-3]
    return text.strip()


if __name__ == "__main__":
    print(f"Model: llama3.2:1b (Ollama, 1.3GB) | Trial 2 - Temp: 0.3 | Top-p: 0.8 | Top-k: 40")
    print(f"{'='*60}\n")
    
    all_results = []
    
    for snippet_name, snippet_text in snippets.items():
        print(f"\n{'='*60}")
        print(f"Processing: {snippet_name}")
        print(f"{'='*60}")
        
        result = extract_parameters(snippet_text, include_links=True)
        print(f"\n{result}\n")
        
        all_results.append({
            'snippet_name': snippet_name,
            'result': result
        })
    
    # Save combined results to YAML file
    output_file = "extracted_parameters_ollama.yaml"
    with open(output_file, 'w') as f:
        f.write(f"# RISC-V Parameter Extraction Results\n")
        f.write(f"# Model: llama3.2:1b (Ollama, local 1.3GB) (Trial 2: Temp 0.3, Top-p 0.8, Top-k 40)\n")
        f.write(f"# Generated: {__import__('datetime').datetime.now().isoformat()}\n\n")
        
        for item in all_results:
            f.write(f"# Source: {item['snippet_name']}\n")
            f.write(item['result'])
            f.write("\n\n")
    
    print(f"\n{'='*60}")
    print(f"Results saved to: {output_file}")
    print(f"{'='*60}")
