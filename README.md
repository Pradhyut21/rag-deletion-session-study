# Conversation history after vector deletion

[Read the report](REPORT.md) · [Local protocol](PLAN.txt) · [Gemini extension](gemini/PLAN.txt) · [Prior art](SOURCES.md)

Public record of a synthetic study. Git history preserves the original hashes as the first commit **after** the local runs, before any Gemini run. No retrospective preregistration is claimed. The title is provisional.

## Reproduce the analysis

Use Python 3.13.5 and run python analyze.py in the repository root. It uses the standard library, checks the hashes of PLAN.txt and new.txt, and validates each of 2,175 local samples against the frozen prompt IDs and notes. Local seed order is 101, 203, 307, 409, 503. T means target, U means strict UNKNOWN, O means other. Question IDs 21–40 are held out. Prefix previous denotes the earlier data, excluded from the confirmatory counts.

To rebuild inputs.json use requirements.txt and prepare.py with the supplied 384-dimensional vectors.json. The optional embed.py used sentence-transformers 3.3.1 and cached all-MiniLM-L6-v2. The workflow uses a Qdrant local collection and LangGraph InMemorySaver. Each run uses 600 held-out responses plus 125 prior-question diagnostics.

For fresh sampling use a clean copy without the three output CSVs q15.csv, q3.csv and llama.csv. Run python sample.py LABEL SERVER_PATH MODEL_PATH with llama.cpp b13435 CPU and the matching Q4_K_M GGUF. The script resumes saved keys, starts a loopback server and logs in the current directory. Qwen 3B exhausted memory after 674 saved responses. resume.py ran the remaining 51 with five slots instead of 20 and unchanged per-slot context. Batching and backend versions can affect sampled replies.

- q15, Qwen/Qwen2.5-1.5B-Instruct-GGUF, SHA256 6A1A2EB6D15622BF3C96857206351BA97E1AF16C30D7A74EE38970E434E9407E
- q3, Qwen/Qwen2.5-3B-Instruct-GGUF, SHA256 626B4A6678B86442240E33DF819E00132D3BA7DDDFE1CDC4FBB18E0A9615C62D
- llama, bartowski/Llama-3.2-1B-Instruct-GGUF, SHA256 6F85A640A97CF2BF5B8E764087B1E83DA0FDB51D7C9FAB7D0FECE9385611DF83

The Gemini runner is untested online. python gemini/run.py --check builds 600 requests offline. The live path requires a free-tier project and GEMINI_API_KEY in the environment. Never commit credentials. No Gemini outputs are included.
