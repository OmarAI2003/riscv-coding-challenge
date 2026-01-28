# RISC-V Parameter Extraction Challenge

**LFX Mentorship Application Project** - AI-assisted extraction of architectural parameters from RISC-V specifications.

## Challenge

Extract configurable architectural parameters from RISC-V ISA specification text snippets using LLMs. Parameters are implementation-defined aspects marked by keywords like "implementation-specific", "by convention", "optional", or "may".

## Approach

Developed two distinct extraction pipelines to demonstrate different model capabilities:

### 1. Gemini 2.5 Flash (Cloud Model)
- **Implementation**: `gemini_ai_params_extractor.py`
- **Model Size**: Large cloud-based API
- **Features**: URL fragment parsing, web scraping for linked specifications
- **Configuration**: Temperature: 0.1, Top-p: 0.8, Top-k: 20
- **Results**: 4 parameters with detailed, accurate descriptions

### 2. Llama 3.2:1b (Local Model)
- **Implementation**: `ollama_ai_params_extractor.py`
- **Model Size**: 1.3GB local model via Ollama
- **Features**: YAML cleaning, anti-hallucination post-processing
- **Configuration**: Temperature: 0.3, Top-p: 0.9, Top-k: 40
- **Results**: 5 parameters demonstrating offline capability

## Key Features

- **Hyperlink Following**: Automatically fetches and parses referenced specification sections using fragment anchors
- **Prompt Engineering**: Iteratively refined prompts to balance extraction completeness with accuracy
- **Output Validation**: Custom YAML cleaning to remove LLM commentary and ensure valid formatting
- **Model Comparison**: Demonstrates trade-offs between large cloud APIs vs. small local models

## Results

Both extractors successfully identify architectural parameters and format them as structured YAML with:
- `name`: Parameter identifier
- `description`: Functional description from specification
- `type`: Data type (size, integer, bitfield, encoding)
- `constraints`: Explicit limitations or "None specified"

See `extracted_parameters_gemini.yaml` and `extracted_parameters_ollama.yaml` for complete outputs.

## Technologies

- **LLMs**: Google Gemini 2.5 Flash, Meta Llama 3.2:1b
- **Frameworks**: Ollama (local inference), Google GenAI SDK
- **Libraries**: BeautifulSoup4 (web scraping), PyYAML, requests
- **Languages**: Python 3.13
