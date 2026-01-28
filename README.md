# RISC-V Parameter Extraction - LFX Code Challenge

Code challenge for LFX program project: **AI-assisted extraction of architectural parameters from RISC-V specifications**

Challenge details: [challengeDescription.md](challengeDescription.md)

## Approach

Implemented two extraction pipelines using different models:

**Gemini 2.5 Flash** (Cloud, large model)
- Temp 0.1, Top-p 0.8, Top-k 20
- Web scraping for linked references with fragment parsing
- **Results**: 4 parameters ([extracted_parameters_gemini.yaml](extracted_parameters_gemini.yaml))

**Llama 3.2:1b** (Local, 1.3GB)
- Temp 0.3, Top-p 0.9, Top-k 40  
- Offline execution with YAML post-processing to remove LLM commentary
- **Results**: 5 parameters ([extracted_parameters_ollama.yaml](extracted_parameters_ollama.yaml))

## Solutions

- Built `clean_yaml_output()` to strip hallucinated text from small models
- Web scraper fetches linked specifications using HTML fragment parsing
- Iterative prompt tuning balanced extraction completeness vs accuracy

## Usage

```bash
# Gemini
export GEMINI_API_KEY="your-key"
python gemini_ai_params_extractor.py

# Ollama
ollama serve
python ollama_ai_params_extractor.py
```
