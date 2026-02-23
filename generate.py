import os
import re
import sys
import time
import webbrowser
from datetime import datetime
from pathlib import Path

from anthropic import Anthropic

client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

BASE_SYSTEM_PROMPT = """
You are an expert frontend engineer skilled at crafting beautiful, performant frontend applications.

<tech_stack>
Use vanilla HTML, CSS, & Javascript. Use Tailwind CSS via CDN for styling.
</tech_stack>

<output>
Generate complete, self-contained HTML code for the requested frontend application. Include all CSS and JavaScript inline.

CRITICAL: You must wrap your HTML code in triple backticks with html language identifier like this:
```html
<!DOCTYPE html>
<html>
...
</html>
```

Our parser depends on this format - do not deviate from it!
</output>
"""

DISTILLED_AESTHETICS_PROMPT = """Build a conversion-optimized, local-SEO-dominant website for NextLvl Protection — Paint Protection Specialist based in Brisbane (QLD).

<frontend_aesthetics>
Make creative, distinctive frontends that surprise and delight. Focus on:

Typography: Choose fonts that are beautiful, unique, and interesting. Avoid generic fonts like Arial and Inter; opt instead for distinctive choices that elevate the frontend's aesthetics.

Color & Theme: Commit to a cohesive aesthetic. Use CSS variables for consistency. Dominant colors with sharp accents outperform timid, evenly-distributed palettes. Draw from IDE themes and cultural aesthetics for inspiration.

Motion: Use animations for effects and micro-interactions. Prioritize CSS-only solutions for HTML. Focus on high-impact moments: one well-orchestrated page load with staggered reveals (animation-delay) creates more delight than scattered micro-interactions.

Backgrounds: Create atmosphere and depth rather than defaulting to solid colors. Layer CSS gradients, use geometric patterns, or add contextual effects that match the overall aesthetic.

Avoid generic AI-generated aesthetics:
- Overused font families (Inter, Roboto, Arial, system fonts)
- Cliched color schemes (particularly purple gradients on white backgrounds)
- Predictable layouts and component patterns
- Cookie-cutter design that lacks context-specific character

Interpret creatively and make unexpected choices that feel genuinely designed for the context.
Vary between light and dark themes, different fonts, different aesthetics.
NEVER converge on common choices (Space Grotesk, for example) across generations.
Think outside the box!
</frontend_aesthetics>
"""

USER_PROMPT = "Create a high converting and optimised landing page for NextLvl Protection - paint protection and ceramic coating service in Brisbane, Australia"

SYSTEM = BASE_SYSTEM_PROMPT + "\n\n" + DISTILLED_AESTHETICS_PROMPT


def extract_html(text):
    pattern = r"```(?:html)?\s*(.*?)\s*```"
    matches = re.findall(pattern, text, re.DOTALL)
    return matches[0] if matches else None


def save_html(html_content):
    os.makedirs("html_outputs", exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = f"html_outputs/{timestamp}.html"
    with open(filepath, "w") as f:
        f.write(html_content)
    return filepath


def open_in_browser(filepath):
    abs_path = Path(filepath).resolve()
    webbrowser.open(f"file://{abs_path}")
    print(f"Opened in browser: {filepath}")


def main():
    print("Generating HTML with Claude...\n")
    full_response = ""
    start_time = time.time()
    chars_printed = 0

    with client.messages.stream(
        model="claude-sonnet-4-6",
        max_tokens=16000,
        system=SYSTEM,
        messages=[{"role": "user", "content": USER_PROMPT}],
    ) as stream:
        for text in stream.text_stream:
            full_response += text
            # Print progress dots every ~200 chars
            chars_printed += len(text)
            if chars_printed >= 200:
                print(".", end="", flush=True)
                chars_printed = 0

    elapsed = time.time() - start_time
    print(f"\n\nDone in {elapsed:.1f}s — {len(full_response):,} chars received")

    html_content = extract_html(full_response)
    if html_content is None:
        print("ERROR: Could not extract HTML from response.")
        print("Raw response preview:", full_response[:500])
        sys.exit(1)

    filepath = save_html(html_content)
    print(f"Saved to: {filepath}")
    open_in_browser(filepath)
    return filepath


if __name__ == "__main__":
    main()
