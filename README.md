# Sketch to App

A developer-friendly pipeline that converts hand-drawn UI sketches or wireframes into fully-functional React components styled with Tailwind CSS. Using vision LLMs via the OpenRouter API, it generates fully responsive layouts in real-time, instantly rendering updates in the browser via Vite's Hot Module Replacement (HMR).

## 🚀 Setup Instructions

Follow these quick steps to get the environment ready:

### 1. Backend Setup
Make sure you have Python 3.8+ installed. From the project root, run:

```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Copy the `.env.example` file to `.env`:

```bash
cp .env.example .env
```

Open `.env` in your editor and insert your OpenRouter API Key (get yours at [OpenRouter Keys](https://openrouter.ai/keys)):

```env
OPENROUTER_API_KEY=sk-or-v1-your_actual_key_here
OPENROUTER_MODEL=~anthropic/claude-sonnet-latest
```

### 3. Frontend Setup
Navigate to the `frontend/` directory and install the Node dependencies:

```bash
cd frontend
npm install
```

---

## 💻 How to Use

1. **Start the Frontend Dev Server**
   Inside `frontend/`, launch the Vite development server:
   ```bash
   npm run dev
   ```
   Open your browser and navigate to the address shown (usually `http://localhost:5173`). You should see a dark waiting screen stating "Waiting for generated UI".

2. **Save your Wireframe**
   Save a picture or sketch of your layout as `wireframe.png` in the project root directory (`./wireframe.png`).

3. **Run the Compiler**
   Open a separate terminal in the project root and execute the compilation script:
   ```bash
   python compiler.py
   ```
   
   If you want to use a different wireframe image or test another model on the fly, you can use arguments:
   ```bash
   # Custom image path
   python compiler.py path/to/my_sketch.jpg
   
   # Override model via CLI
   python compiler.py --model openai/gpt-4o
   ```

4. **Observe Realtime Rendering**
   The python script will read the image, communicate with OpenRouter, extract the React code, and write it to `frontend/src/App.jsx`. Vite will automatically apply the changes with HMR without losing the state.

---

## 🧠 Supported Models & Costs

OpenRouter supports a variety of vision-enabled models. Here are some of the best recommendations to configure in your `.env` or `--model` parameter:

| Model ID | Provider | Ideal For | Approximate Cost (per 1k tokens) |
|---|---|---|---|
| `~anthropic/claude-sonnet-latest` | Anthropic | **Recommended**. Exceptional visual interpretation, layout logic, and responsive CSS. | ~$0.003 (Input) / $0.015 (Output) |
| `openai/gpt-4o` | OpenAI | Extremely fast response time, clean grids, and robust mock data generation. | ~$0.0025 (Input) / $0.010 (Output) |
| `google/gemini-3.5-flash` | Google | Highly cost-efficient, great speed, and excellent parsing. | ~$0.000075 (Input) / $0.0003 (Output) |
| `anthropic/claude-sonnet-4` | Anthropic | Solid alternative version, highly capable. | ~$0.003 (Input) / $0.015 (Output) |

---

## 🛠️ Troubleshooting

### 1. "Warning: No markdown code block found in response"
If the vision model returns conversational text alongside the code, the script includes a fallback that will clean the output and write it. If Vite displays compile errors, open `frontend/src/App.jsx` and manually remove any leading text like *"Here is the React component..."*.

### 2. Vite HMR is not updating the page
- Verify that `vite` is running and the browser console has no websocket connection errors.
- Check if your antivirus/firewall is blocking `localhost` ports.
- Restart the dev server: `npm run dev -- --force`.

### 3. API Errors
- **401 Unauthorized**: Check that `OPENROUTER_API_KEY` is pasted correctly in `.env` (no spaces, quotes or carriage returns).
- **402 Payment Required**: Make sure your OpenRouter account has positive credits. Vision models require API usage credits.
- **429 Too Many Requests**: You have hit rate limits. Try another model (e.g., `google/gemini-2.0-flash-001`) or wait a minute before retrying.
