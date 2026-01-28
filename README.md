# RISC-V Parameter Extraction - LFX Code Challenge

Code challenge submission for the LFX program project: **AI-assisted extraction of architectural parameters from RISC-V specifications**

See [challengeDescription.md](challengeDescription.md) for full challenge requirements.

## Overview

This repository demonstrates AI-powered extraction of architectural parameters from RISC-V ISA specification snippets. Parameters are identified by keywords like "implementation-specific", "by convention", "optional", "may/might/should".

## Approach

Implemented two distinct extraction pipelines to showcase different model capabilities:

### 1. Gemini 2.5 Flash (Cloud Model)
- **Model**: gemini-2.5-flash (large context, cloud API)
- **Parameters**: Temperature 0.1, Top-p 0.8, Top-k 20
- **Features**: 
  - Web scraping for linked references
  - Fragment-based URL parsing (#anchors)
  - High accuracy with detailed descriptions
- **Results**: 4 parameters extracted ([extracted_parameters_gemini.yaml](extracted_parameters_gemini.yaml))

### 2. Llama 3.2:1b (Local Model)
- **Model**: llama3.2:1b via Ollama (1.3GB, local/offline)
- **Parameters**: Temperature 0.3, Top-p 0.9, Top-k 40
- **Features**:
  - Completely local execution
  - YAML post-processing to remove LLM commentary
  - Iterative prompt refinement for small model optimization
- **Results**: 5 parameters extracted ([extracted_parameters_ollama.yaml](extracted_parameters_ollama.yaml))

## Key Challenges & Solutions

**Challenge**: Small local models tend to hallucinate constraints and add conversational text
- **Solution**: Implemented `clean_yaml_output()` function to strip LLM commentary and enforce strict YAML-only responses

**Challenge**: Specifications contain hyperlinks to additional context
- **Solution**: Built web scraper with HTML fragment parsing to fetch and include linked content

**Challenge**: Balancing extraction completeness vs. accuracy
- **Solution**: Tested multiple temperature/sampling configurations through trial-and-error approach

## Results Comparison

| Model | Parameters Found | Characteristics |
|-------|-----------------|-----------------|
| Gemini 2.5 Flash | 4 | Precise, detailed descriptions, no hallucinations |
| Llama 3.2:1b | 5 | Good coverage, required post-processing, some noise |

Both models successfully identified implementation-specific parameters, demonstrating the viability of both cloud and edge AI for specification analysis.

## Usage

**Gemini**:
```bash
export GEMINI_API_KEY="your-api-key"
python gemini_ai_params_extractor.py
```

**Ollama** (requires Ollama running locally):
```bash
ollama serve  # Start server
python ollama_ai_params_extractor.py
```
