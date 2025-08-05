# System Info GPT-OSS-120b Test

This project was created as a test implementation using **gpt-oss-120b**, the latest open-source language model from OpenAI. The script demonstrates basic system information gathering capabilities while showcasing the capabilities of this powerful new open-weight model.

## About GPT-OSS-120b

GPT-OSS-120b is OpenAI's state-of-the-art open-weight language model that delivers exceptional reasoning capabilities and real-world performance at low cost. Key features include:

- **117B total parameters** with **5.1B active parameters per token**
- **Apache 2.0 license** - permissive licensing for commercial use
- **128k context length** - supports long-form conversations and documents
- **Native tool use** - built-in support for function calling and external tools
- **Chain-of-thought reasoning** - full transparency into model reasoning process
- **Efficient deployment** - runs on a single 80GB GPU (H100)

## Project Overview

This repository contains a simple Python script that demonstrates:

- System information gathering
- Network interface detection
- Basic hardware information retrieval
- Integration with the gpt-oss-120b model capabilities

The project serves as a practical example of how developers can leverage OpenAI's open-source models for building useful applications.

## Installation

1. Clone this repository:

```bash
git clone <repository-url>
cd sysinfo-gpt-oss-120b
```

2. Create and activate a virtual environment (recommended):

```bash
# Create virtual environment
python -m venv venv

# Activate on Windows
venv\Scripts\Activate.ps1

# Activate on macOS/Linux
source venv/bin/activate
```

3. Install required dependencies:

```bash
pip install -r requirements.txt
```

4. Run the script:

```bash
python main.py
```

## Requirements

- Python 3.8+
- Required packages listed in `requirements.txt`

## Resources

Learn more about GPT-OSS-120b and how to use it:

- **Model Card**: [Official Model Documentation](https://cdn.openai.com/pdf/419b6906-9da6-406c-a19d-1bb078ac7637/oai_gpt-oss_model_card.pdf)
- **Blog Post**: [Introducing GPT-OSS](https://openai.com/index/introducing-gpt-oss/)
- **GitHub Repository**: [OpenAI GPT-OSS](https://github.com/openai/gpt-oss)
- **Chat Interface**: [GPT-OSS Playground](https://gpt-oss.com/)
- **Local Deployment Guide**: [How to Run Models Locally](https://cookbook.openai.com/topic/gpt-oss)

## Running GPT-OSS Models Locally

The GPT-OSS models can be run locally using various frameworks:

### Using Transformers

```python
from transformers import pipeline
import torch

model_id = "openai/gpt-oss-120b"
pipe = pipeline(
    "text-generation",
    model=model_id,
    torch_dtype="auto",
    device_map="auto",
)
```

### Using vLLM

```bash
pip install vllm
vllm serve openai/gpt-oss-120b
```

### Using Ollama

```bash
ollama pull gpt-oss:120b
ollama run gpt-oss:120b
```

## Troubleshooting

During the development of this project, we encountered a platform-specific issue that highlights the iterative nature of working with AI models:

### Issue: socket.AF_PACKET AttributeError on Windows

The initial implementation encountered the following error on Windows:

```
Traceback (most recent call last):
  File "main.py", line 260, in <module>
    launch_gui()
  File "main.py", line 236, in launch_gui
    _refresh_text(txt)
  File "main.py", line 216, in _refresh_text
    widget.insert(tk.END, collect_system_info())
  File "main.py", line 158, in collect_system_info
    elif addr.family == socket.AF_PACKET:
                        ^^^^^^^^^^^^^^^^
AttributeError: module 'socket' has no attribute 'AF_PACKET'
```

This error occurred because `socket.AF_PACKET` is a Linux-specific constant that's not available on Windows. The `AF_PACKET` address family is used for raw packet access on Linux systems, which doesn't exist in the Windows socket implementation.

### Resolution Process

This issue demonstrates that **gpt-oss-120b was not able to one-shot this prompt** for cross-platform compatibility. The model initially generated code that worked on Linux but failed on Windows.

After prompting the model to troubleshoot and fix the issue, it provided a solution that involved platform-specific checks and alternative approaches for Windows compatibility. The fix involved:

- Adding platform detection to handle Windows vs Linux differences
- Using appropriate socket address families for each platform
- Implementing fallback mechanisms for unsupported features

Unfortunately, the exact diff of the fix was lost when signing up with the Hugging Face account on the chat interface, but the resolution involved conditional imports and platform-specific network interface handling.

### Lesson Learned

This experience highlights the importance of:

- Testing code on target platforms during development
- Understanding platform-specific limitations in Python modules
- Iterative refinement when working with AI-generated code
- Cross-platform compatibility considerations from the start
