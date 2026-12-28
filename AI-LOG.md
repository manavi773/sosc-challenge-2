## 1. Tool and Model
I used OpenCode with NVIDIA's **Nemotron 3.5 Lightning 30B-A3B** open-weights model.
- Hugging Face: https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16

## 2. Most Helpful Prompt
```text
Work inside this folder (sosc-challenge-2) and follow the plan from earlier.
Inspect README.md and checker.py:
1. List any gaps between checker.py and the checks described in README.md.
2. Complete the "How to Run It" section in README.md from clone to execution.
3. Add clear error handling and run checker.py on this folder so any mistakes stay in the session.
```

It caught the exact gaps between `checker.py` and `README.md`, ran the code so the mistakes stayed in the session, fixed most of the bugs, and made `README.md` much clearer.

## 3. When the AI Was Wrong
The AI had counter bugs, emoji crashes in the console, guessed code, said a folder test passed when it hit GitHub, and called it done too early. I caught it by pasting the exact wrong output (like `3 [WARN]` with `x 3 error(s)`), asking it to compare the code with `README.md`, and making it run the tool to show real results until every bug was fixed.

## 4. Most Important Decision
I made the AI run the tool and show the output after every edit, so I could spot every error in the output and ask it to fix it.