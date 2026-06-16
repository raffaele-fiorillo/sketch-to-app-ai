#!/usr/bin/env python3
import os
import re
import sys
import base64
import argparse
import mimetypes
import requests
import json
import subprocess
from dotenv import load_dotenv

def encode_image_to_base64(image_path):
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image file not found: {image_path}")

    with open(image_path, "rb") as f:
        image_b64 = base64.b64encode(f.read()).decode("utf-8")

    mime_type, _ = mimetypes.guess_type(image_path)
    mime_type = mime_type or "image/png"
    return image_b64, mime_type

def build_openai_payload_custom(image_b64, mime_type, model, system_prompt, user_text):
    return {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": user_text},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{mime_type};base64,{image_b64}"
                        }
                    }
                ]
            }
        ],
        "max_tokens": 8192
    }

def build_anthropic_payload_custom(image_b64, mime_type, model, system_prompt, user_text):
    return {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": user_text},
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": mime_type,
                            "data": image_b64
                        }
                    }
                ]
            }
        ],
        "max_tokens": 8192
    }

def build_payload_custom(image_b64, mime_type, model, system_prompt, user_text):
    if "claude" in model.lower() or "anthropic" in model.lower():
        return build_anthropic_payload_custom(image_b64, mime_type, model, system_prompt, user_text)
    else:
        return build_openai_payload_custom(image_b64, mime_type, model, system_prompt, user_text)

def build_openai_payload_text_only(model, system_prompt, user_text):
    return {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_text}
        ],
        "max_tokens": 8192
    }

def build_anthropic_payload_text_only(model, system_prompt, user_text):
    return {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": user_text}
                ]
            }
        ],
        "max_tokens": 8192
    }

def build_payload_text_only(model, system_prompt, user_text):
    if "claude" in model.lower() or "anthropic" in model.lower():
        return build_anthropic_payload_text_only(model, system_prompt, user_text)
    else:
        return build_openai_payload_text_only(model, system_prompt, user_text)

def call_openrouter(payload, api_key):
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost",
        "X-Title": "sketch-to-app"
    }

    response = requests.post(url, headers=headers, json=payload, timeout=120)
    response.raise_for_status()

    try:
        return response.json()["choices"][0]["message"]["content"]
    except (KeyError, IndexError, ValueError) as err:
        raise ValueError(f"Invalid response format from OpenRouter: {err}")

def extract_code(raw_text):
    # Extract React component from markdown block
    match = re.search(r"```(?:jsx|javascript|js)?\s*\n(.*?)```", raw_text, re.DOTALL)
    if match:
        return match.group(1).strip()

    # Fallback for truncated code blocks
    match_truncated = re.search(r"```(?:jsx|javascript|js)?\s*\n(.*)", raw_text, re.DOTALL)
    if match_truncated:
        print("Warning: Truncated code block detected. Extracting partial code.")
        return match_truncated.group(1).strip()

    return raw_text.strip()

def write_component(code, output_path):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(code)
    print(f"File updated: {output_path}")

def validate_jsx(file_path):
    """Runs validate.mjs and returns (is_valid, error_message)"""
    try:
        res = subprocess.run(
            ["node", "frontend/validate.mjs", file_path],
            capture_output=True,
            text=True,
            check=False
        )
        if res.returncode == 0:
            return True, ""
        else:
            return False, res.stderr.strip() or res.stdout.strip()
    except Exception as e:
        return False, f"Failed to run validator: {str(e)}"

def format_page_info(page_label):
    # e.g., "Profit & Loss" -> key="profit_loss", component_name="ProfitLoss"
    clean_label = re.sub(r'[^a-zA-Z0-9\s]', '', page_label)
    key = "_".join(clean_label.lower().split())
    component_name = "".join(word.capitalize() for word in clean_label.split())
    if not component_name:
        component_name = "Page"
    return {
        "label": page_label.strip(),
        "key": key,
        "component_name": component_name,
        "filename": f"{component_name}.jsx"
    }

def analyze_sketch(image_b64, mime_type, model, api_key):
    system_prompt = (
        "You are a frontend development system. Your task is to analyze the UI sketch image "
        "and return a JSON array containing the names of the distinct pages, tabs, or views "
        "shown in the navigation menu or layout (e.g. [\"Dashboard\", \"Stock\", \"Investment\", \"Projects\", \"Settings\"]). "
        "Do not write any introductory text, explanation, markdown formatting, or comments. "
        "Return EXCLUSIVELY a JSON array."
    )
    user_text = "Return the list of pages as JSON."
    
    payload = build_payload_custom(image_b64, mime_type, model, system_prompt, user_text)
    print("Step 1: Analyzing sketch to identify views/pages...")
    raw_response = call_openrouter(payload, api_key)
    
    # Try to extract JSON from response
    match = re.search(r"(\[.*?\])", raw_response, re.DOTALL)
    if match:
        json_str = match.group(1)
    else:
        json_str = raw_response.strip()
        
    try:
        pages = json.loads(json_str)
        if isinstance(pages, list) and all(isinstance(p, str) for p in pages):
            formatted_pages = [format_page_info(p) for p in pages if p.strip()]
            if formatted_pages:
                return formatted_pages
    except Exception as e:
        print(f"Warning: Failed to parse JSON response: {e}. Falling back to default list.")
    
    return [
        format_page_info("Dashboard"),
        format_page_info("Stock"),
        format_page_info("Investment"),
        format_page_info("Projects"),
        format_page_info("Settings")
    ]

def generate_and_validate_page(image_b64, mime_type, model, api_key, page_info):
    label = page_info["label"]
    component_name = page_info["component_name"]
    filename = f"frontend/src/pages/{page_info['filename']}"
    
    system_prompt = f"""You are a senior frontend developer. Create a clean React page component named '{component_name}' for the '{label}' section of the UI sketch shown in the image.

Mandatory rules:
1. Return EXCLUSIVELY a markdown code block (```jsx ... ```) containing a valid, complete React component, with an `export default` on a component named `{component_name}`.
2. Do not include any introductory text, explanations, or conversational comments before or after the code block.
3. Use Tailwind CSS exclusively for styling. Do not use custom CSS or inline styles.
4. For icons, use standard HTML/unicode characters or basic inline SVGs. Do not import external icon libraries.
5. Populate the view with realistic mock data and render it using clean React loops (e.g. .map() for tables, grids, cards).
6. Implement interactive state within the page where appropriate (e.g., local search, filters).
7. Do not write any code comments mentioning AI or automated generators. Code must look manually written.
8. The component must compile and parse without syntax errors.
9. It must accept a 'darkMode' prop (boolean) and style itself to support both light and dark backgrounds using conditional Tailwind classes.
"""
    user_text = f"Generate the React component '{component_name}' for the page '{label}'."
    
    payload = build_payload_custom(image_b64, mime_type, model, system_prompt, user_text)
    
    attempts = 3
    for attempt in range(attempts):
        print(f"Generating page component '{label}' ({component_name}) [Attempt {attempt + 1}/{attempts}]...")
        raw_text = call_openrouter(payload, api_key)
        code = extract_code(raw_text)
        
        write_component(code, filename)
        
        is_valid, error_msg = validate_jsx(filename)
        if is_valid:
            print(f"Successfully validated component: {filename}")
            return True
            
        print(f"Validation failed for {filename}: {error_msg}")
        
        # Build self-healing feedback payload
        healing_prompt = f"""You are a senior frontend developer. The React component you generated for '{label}' has a JSX/JS syntax validation error.

Error details:
{error_msg}

Here is the code that failed validation:
```jsx
{code}
```

Please correct the syntax error and return the full updated component.
Mandatory rules:
1. Return EXCLUSIVELY a markdown code block (```jsx ... ```) containing the corrected component.
2. Do not include introductory text, explanations, or comments about AI.
"""
        payload = build_payload_text_only(model, "You are a senior frontend developer.", healing_prompt)
        
    print(f"Error: Failed to generate a valid component for page '{label}' after {attempts} attempts.")
    return False

def assemble_app(model, api_key, pages_info):
    page_imports = []
    for p in pages_info:
        comp = p["component_name"]
        page_imports.append(f'import {comp} from "./pages/{comp}";')
    
    imports_str = "\n".join(page_imports)
    switch_cases_str = "\n".join(f'    case "{p["key"]}": return <{p["component_name"]} darkMode={{darkMode}} />;' for p in pages_info)
    
    system_prompt = """You are a senior frontend developer. Generate the main 'App.jsx' entrypoint that ties all the individual page components together.

Mandatory rules:
1. Return EXCLUSIVELY a markdown code block (```jsx ... ```) containing the entrypoint component named 'App'.
2. Implement the main layout, sidebar/navigation, responsive toggle, notifications indicator, user profile panel, and a theme toggle for 'darkMode' state.
3. Maintain 'darkMode' state and pass it down as a prop to all the page components.
4. Use React state to switch the active page. Import the page components and render the active page based on the selected tab/nav item.
5. Use Tailwind CSS exclusively.
6. Do not include any comments or markers indicating AI generation.
"""

    user_text = f"""Please generate App.jsx.
The page components have already been created and can be imported like this:
{imports_str}

The navigation items should be:
{json.dumps([{ 'key': p['key'], 'label': p['label'] } for p in pages_info], indent=2)}

Here is the logic to render the active tab:
```jsx
const renderContent = () => {{
  switch (activeTab) {{
{switch_cases_str}
    default: return null;
  }}
}};
```

Make sure the main App component has:
- A responsive layout with a toggleable sidebar
- Header with page title, current date, notifications button, and user avatar
- Theme toggle to switch `darkMode` state
- Styling tailored to support both light mode and dark mode
"""

    payload = build_payload_text_only(model, system_prompt, user_text)
    
    attempts = 3
    filename = "frontend/src/App.jsx"
    for attempt in range(attempts):
        print(f"Assembling App.jsx [Attempt {attempt + 1}/{attempts}]...")
        raw_text = call_openrouter(payload, api_key)
        code = extract_code(raw_text)
        
        write_component(code, filename)
        
        is_valid, error_msg = validate_jsx(filename)
        if is_valid:
            print("Successfully validated App.jsx")
            return True
            
        print(f"Validation failed for App.jsx: {error_msg}")
        
        healing_prompt = f"""You are a senior frontend developer. The React entrypoint 'App.jsx' has a JSX/JS syntax validation error.

Error details:
{error_msg}

Here is the code that failed validation:
```jsx
{code}
```

Please correct the syntax error and return the full updated component.
Mandatory rules:
1. Return EXCLUSIVELY a markdown code block (```jsx ... ```) containing the corrected component.
2. Do not include introductory text, explanations, or comments about AI.
"""
        payload = build_payload_text_only(model, "You are a senior frontend developer.", healing_prompt)
        
    print(f"Error: Failed to generate a valid App.jsx after {attempts} attempts.")
    return False

def main():
    parser = argparse.ArgumentParser(description="Convert a UI sketch into React/Tailwind code.")
    parser.add_argument("image_path", nargs="?", default="wireframe.png", help="Path to UI sketch image")
    parser.add_argument("--model", "-m", help="OpenRouter model override")
    args = parser.parse_args()

    load_dotenv()
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        print("Error: OPENROUTER_API_KEY not found. Please check your .env file.")
        sys.exit(1)

    model = args.model or os.getenv("OPENROUTER_MODEL") or "~anthropic/claude-sonnet-latest"
    print(f"Compiling sketch '{args.image_path}' using {model}...")

    try:
        image_b64, mime_type = encode_image_to_base64(args.image_path)
        
        # Step 1: Analyze pages in the sketch
        pages = analyze_sketch(image_b64, mime_type, model, api_key)
        print(f"Identified pages: {[p['label'] for p in pages]}")
        
        # Step 2 & 3: Generate and validate each page component
        successful_pages = []
        for p in pages:
            ok = generate_and_validate_page(image_b64, mime_type, model, api_key, p)
            if ok:
                successful_pages.append(p)
                
        if not successful_pages:
            print("Error: No page components were generated successfully. Aborting assembly.")
            sys.exit(1)
            
        # Step 4: Assemble everything into App.jsx
        ok = assemble_app(model, api_key, successful_pages)
        if not ok:
            print("Error: App assembly failed.")
            sys.exit(1)
            
        print("Done! Application compiled successfully with zero syntax errors.")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
