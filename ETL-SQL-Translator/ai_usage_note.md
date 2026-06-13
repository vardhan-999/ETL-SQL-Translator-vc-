# AI Usage Note

This project calls an external LLM endpoint if environment variables are provided. For local testing, set `LLM_API_URL` and optionally `LLM_API_KEY` in a `.env` file. The repository includes a safe fallback that will still perform SQLGlot translations without an LLM.
