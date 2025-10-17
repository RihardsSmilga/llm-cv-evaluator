import os
import json
import argparse
import re
from google import genai
from config import API_KEY 

# Instantiate Gemini client
client = genai.Client(api_key=API_KEY)

# -----------------------------
# Helper functions
# -----------------------------

def read_file(path: str) -> str:
    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def save_json(obj, path: str):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)

def send_to_model(prompt: str) -> str:
    """Send the prompt to Gemini Flash 2.5 and return the raw text response."""
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )
    return response.text

def extract_json(text: str):
    """Extract JSON even if wrapped in ```json code blocks."""
    # Remove code block markers
    cleaned = re.sub(r"^```json\s*|\s*```$", "", text.strip(), flags=re.MULTILINE)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        # Fallback: return raw text in summary
        return {
            "match_score": None,
            "summary": text.strip(),
            "strengths": [],
            "missing_requirements": [],
            "verdict": None
        }

def save_markdown_report(json_data, output_folder, cv_index):
    """
    Generate a short Markdown overview from the JSON and save as cvN_report.md
    """
    md_content = f"# CV {cv_index} Report\n\n"
    md_content += f"**Match Score:** {json_data.get('match_score', 'N/A')}\n\n"
    md_content += f"**Verdict:** {json_data.get('verdict', 'N/A')}\n\n"
    md_content += f"**Summary:**\n{json_data.get('summary', 'N/A')}\n\n"

    strengths = json_data.get("strengths", [])
    missing = json_data.get("missing_requirements", [])

    if strengths:
        md_content += "**Strengths:**\n"
        for s in strengths:
            md_content += f"- {s}\n"
        md_content += "\n"

    if missing:
        md_content += "**Missing Requirements:**\n"
        for m in missing:
            md_content += f"- {m}\n"
        md_content += "\n"

    report_path = os.path.join(output_folder, f"cv{cv_index}_report.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(md_content)

    print(f"Saved Markdown report for CV {cv_index} → {report_path}\n")

# -----------------------------
# Main function
# -----------------------------

def main():
    script_dir = os.path.dirname(__file__)

    parser = argparse.ArgumentParser(description="Compare JD with CVs using Gemini Flash 2.5.")
    parser.add_argument("--jd", default=os.path.join(script_dir, "jd.txt"), help="Path to the Job Description .txt file")
    parser.add_argument("--prompt", default=os.path.join(script_dir, "prompt.md"), help="Path to your prompt.md file")
    args = parser.parse_args()

    if not API_KEY:
        print("Error: API_KEY not found in config.py.")
        return

    jd_text = read_file(args.jd)
    user_prompt = read_file(args.prompt)

    cvs_folder = os.path.join(script_dir, "sample_inputs")
    cv_files = [os.path.join(cvs_folder, f"cv{i}.txt") for i in range(1, 4)]

    outputs_folder = os.path.join(script_dir, "outputs")
    os.makedirs(outputs_folder, exist_ok=True)

    for i, cv_path in enumerate(cv_files, start=1):
        cv_text = read_file(cv_path)

        full_prompt = (
            f"{user_prompt}\n\n"
            f"---BEGIN JOB DESCRIPTION---\n{jd_text}\n---END JOB DESCRIPTION---\n\n"
            f"---BEGIN CV {i}---\n{cv_text}\n---END CV {i}---"
        )

        print("\n============================")
        print(f"PROMPT FOR CV {i} (to be sent to Gemini):")
        print("============================\n")
        print(full_prompt)
        print("\n============================\nSending...\n")

        raw_output = send_to_model(full_prompt)
        structured_data = extract_json(raw_output)

        # Save JSON
        output_file = os.path.join(outputs_folder, f"cv{i}.json")
        save_json(structured_data, output_file)

        # Save Markdown report
        save_markdown_report(structured_data, outputs_folder, i)

# -----------------------------
# Entry point
# -----------------------------

if __name__ == "__main__":
    main()
