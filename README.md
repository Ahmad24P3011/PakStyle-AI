# PakStyle-AI

PakStyle-AI is an AI-powered shopping assistant built with **LangGraph**, **LangChain**, **OpenAI**, and **Streamlit**.

The application understands natural language queries such as:

> "Show me 3 men's unstitched suits under Rs. 5000"

It extracts the user's requirements, searches product datasets from multiple Pakistani clothing brands, filters the results, ranks them, and displays the best matches.

## Features

- Natural language product search
- LangGraph workflow
- OpenAI-powered query understanding
- Parallel search across multiple brand datasets
- Budget, gender, and condition filtering
- Streamlit web interface

## Tech Stack

- Python
- LangGraph
- LangChain
- OpenAI
- Streamlit
- Pydantic

## Installation

```bash
git clone <repository-url>
cd PakStyle-AI

python -m venv .venv

# Windows
.venv\Scripts\activate

pip install -r requirements.txt
```

Create a `.env` file and add your OpenAI API key:

```env
OPENAI_API_KEY=your_api_key_here
```

## Run

```bash
streamlit run ui/app.py
```

## Project Structure

```
agents/
config/
data/
graph/
models/
ui/
utils/
```

## Future Improvements

- Live brand integrations
- Vector search
- User preferences
- Multi-language support

## License

MIT License