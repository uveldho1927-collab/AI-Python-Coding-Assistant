# -*- coding: utf-8 -*-
"""
AI Python Coding Assistant
Powered by Google Gemini and Gradio
Deployed on Render
"""

# ==========================================
# IMPORTS
# ==========================================

import os
import re
import io
import sys
import time
import tempfile
import subprocess
import threading

import gradio as gr
from google import genai


# ==========================================
# GEMINI API CONFIGURATION
# ==========================================

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY is not configured in Render!"
    )

client = genai.Client(api_key=API_KEY)

MODEL_NAME = "gemini-3.5-flash-lite"

EXECUTION_TIMEOUT = 10

# Shared execution state
process_lock = threading.Lock()
current_process = None
stop_requested = False


# ==========================================
# GEMINI AI
# ==========================================

def ask_ai(action, prompt_text, editor_code):

    if action == "generate":

        if not prompt_text.strip():
            return "Please describe the Python program you want."

        prompt = f"""
You are an expert Python programmer.

Create a complete Python program for this request:

{prompt_text}

Requirements:
- Return working Python code.
- Put code inside a ```python code block.
- Explain briefly after the code.
"""

    elif action == "explain":

        if not editor_code.strip():
            return "Enter Python code to explain."

        prompt = f"""
Explain the following Python code in simple language.

Code:
{editor_code}
"""

    elif action == "debug":

        if not editor_code.strip():
            return "Enter Python code to debug."

        prompt = f"""
Find and fix errors in this Python code.

Code:
{editor_code}

Return:
1. Corrected code inside a ```python code block.
2. A short explanation of the errors.
"""

    else:
        return "Unknown AI action."

    try:

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        return response.text or "No response received."

    except Exception as error:

        return f"AI Error:\n{error}"


# ==========================================
# EXTRACT PYTHON CODE
# ==========================================

def extract_python_code(response):

    if not response.strip():
        return "", "No AI response found."

    pattern = r"```([^\r\n`]*)\r?\n(.*?)```"

    matches = re.findall(
        pattern,
        response,
        re.DOTALL
    )

    python_blocks = []

    for language, code in matches:

        if language.strip().lower() in (
            "python", "py", ""
        ):
            python_blocks.append(code.strip())

    if python_blocks:

        return (
            "\n\n".join(python_blocks),
            "AI code inserted."
        )

    if matches:

        return matches[0][1].strip(), "Code extracted."

    return response.strip(), "AI response inserted."


# ==========================================
# RUN PYTHON CODE
# ==========================================

def run_python_code(code):

    global current_process, stop_requested

    if not code or not code.strip():
        return "Write or insert Python code first."

    with process_lock:

        if current_process is not None:
            return "A program is already running."

        stop_requested = False

    temp_path = None

    output = "Running Python program...\n\n"

    start_time = time.monotonic()

    try:

        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".py",
            delete=False,
            encoding="utf-8"
        ) as file:

            file.write(code)
            temp_path = file.name

        # Do not expose the Gemini API key
        # to the executed child process.

        child_env = os.environ.copy()
        child_env.pop("GEMINI_API_KEY", None)

        process = subprocess.Popen(
            [sys.executable, "-u", temp_path],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
            cwd=tempfile.gettempdir(),
            env=child_env
        )

        with process_lock:
            current_process = process

        start_time = time.monotonic()

        while process.poll() is None:

            with process_lock:
                should_stop = stop_requested

            if should_stop:

                process.kill()

                output += "Execution stopped by user.\n"
                break

            if time.monotonic() - start_time > EXECUTION_TIMEOUT:

                process.kill()

                output += (
                    "Execution stopped: Time limit exceeded.\n"
                )
                break

            time.sleep(0.1)

        remaining_output, _ = process.communicate()

        output += remaining_output or ""

        with process_lock:
            was_stopped = stop_requested

        if was_stopped:
            pass

        elif time.monotonic() - start_time > EXECUTION_TIMEOUT:

            pass

        elif process.returncode == 0:

            output += "\nProgram finished successfully."

        else:

            output += (
                f"\nProgram exited with code "
                f"{process.returncode}."
            )

    except Exception as error:

        output += f"\nExecution error:\n{error}"

    finally:

        with process_lock:

            current_process = None
            stop_requested = False

        if temp_path and os.path.exists(temp_path):

            os.remove(temp_path)

    return output


# ==========================================
# STOP PYTHON EXECUTION
# ==========================================

def stop_python_code():

    global stop_requested

    with process_lock:

        stop_requested = True
        process = current_process

    if process is not None:

        try:

            process.kill()
            return "Program stopped."

        except Exception as error:

            return f"Stop error: {error}"

    return "No running program."


# ==========================================
# THEME / CSS
# ==========================================

CUSTOM_CSS = """

body, .gradio-container {
    background: #10141D !important;
    color: #E5E7EB !important;
}

.gradio-container {
    max-width: 100% !important;
    padding: 12px !important;
}

.header-box, .panel {
    background: #191F2B !important;
    border-radius: 12px !important;
    padding: 14px !important;
    border: none !important;
}

.header-title {
    color: #E5E7EB !important;
    font-size: 25px !important;
    font-weight: bold !important;
}

.panel-title {
    color: #E5E7EB !important;
    font-size: 18px !important;
    font-weight: bold !important;
}

textarea, .cm-editor, .cm-gutters {
    background: #080D14 !important;
    color: #FFFFFF !important;
}

button {
    border-radius: 7px !important;
}

#generate-btn {
    background: #3B82F6 !important;
}

#insert-btn, #run-btn {
    background: #15803D !important;
}

#stop-btn {
    background: #B91C1C !important;
}

#clear-btn {
    background: #4B5563 !important;
}

#editor {
    border: 2px solid #3B82F6 !important;
    border-radius: 8px !important;
}

.console-box textarea {
    color: #A7F3D0 !important;
    font-family: monospace !important;
}

"""


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def get_editor_code(value):

    if isinstance(value, dict):

        value = value.get(
            "code",
            value.get("value", "")
        )

    if value is None:
        return ""

    return str(value)


# ==========================================
# AI FUNCTIONS
# ==========================================

def generate_code_action(prompt, code):

    return ask_ai(
        "generate",
        prompt or "",
        get_editor_code(code)
    )


def explain_code_action(prompt, code):

    editor_code = get_editor_code(code)

    if not editor_code.strip():

        return (
            "Please enter Python code "
            "in the editor first."
        )

    return ask_ai(
        "explain",
        prompt or "",
        editor_code
    )


def debug_code_action(prompt, code):

    editor_code = get_editor_code(code)

    if not editor_code.strip():

        return (
            "Please enter Python code "
            "in the editor first."
        )

    return ask_ai(
        "debug",
        prompt or "",
        editor_code
    )


# ==========================================
# INSERT AI CODE
# ==========================================

def insert_code(response):

    code, message = extract_python_code(response)

    if not code:
        return "", message

    return code, message


# ==========================================
# SAVE PYTHON FILE
# ==========================================

def save_python(code):

    code = get_editor_code(code)

    if not code.strip():

        raise gr.Error(
            "Python editor is empty!"
        )

    path = os.path.join(
        tempfile.gettempdir(),
        "AI_Generated_Code.py"
    )

    with open(
        path,
        "w",
        encoding="utf-8"
    ) as file:

        file.write(code)

    return path


# ==========================================
# RUN CODE ACTION
# ==========================================

def run_code_action(code):

    return run_python_code(
        get_editor_code(code)
    )


# ==========================================
# CLEAR FUNCTIONS
# ==========================================

def clear_editor():

    return ""


def clear_console():

    return ""


# ==========================================
# FRONTEND
# ==========================================

with gr.Blocks(
    css=CUSTOM_CSS,
    title="AI Python Coding Assistant",
    theme=gr.themes.Base(
        primary_hue="blue",
        neutral_hue="slate"
    )
) as demo:

    # ======================================
    # HEADER
    # ======================================

    with gr.Row(elem_classes="header-box"):

        gr.Markdown(
            "# AI Python Coding Assistant",
            elem_classes="header-title"
        )

        gr.Markdown(
            "Generate • Explain • Debug • Run"
        )

    # ======================================
    # AI ASSISTANT PANEL
    # ======================================

    with gr.Group(elem_classes="panel"):

        gr.Markdown(
            "### AI Assistant",
            elem_classes="panel-title"
        )

        prompt_box = gr.Textbox(
            label="",
            placeholder=(
                "Describe the Python program "
                "you want..."
            ),
            lines=2,
            max_lines=3,
            container=False
        )

        with gr.Row():

            generate_btn = gr.Button(
                "Generate Code",
                variant="primary",
                elem_id="generate-btn"
            )

            explain_btn = gr.Button(
                "Explain Code",
                variant="secondary"
            )

            debug_btn = gr.Button(
                "Debug Code",
                variant="secondary"
            )

        ai_output = gr.Textbox(
            label="AI Response",
            lines=5,
            max_lines=10,
            interactive=False
        )

        insert_btn = gr.Button(
            "Insert AI Code into Editor",
            variant="primary",
            elem_id="insert-btn"
        )

        insert_status = gr.Textbox(
            label="Insert Status",
            visible=False,
            interactive=False
        )

    # ======================================
    # PYTHON CODE EDITOR
    # ======================================

    with gr.Group(elem_classes="panel"):

        gr.Markdown(
            "### Python Code Editor",
            elem_classes="panel-title"
        )

        code_editor = gr.Code(
            label="",
            language="python",
            lines=14,
            interactive=True,
            buttons=["copy", "download"],
            elem_id="editor"
        )

        with gr.Row():

            copy_btn = gr.Button(
                "Copy Code",
                variant="secondary"
            )

            save_btn = gr.Button(
                "Save Python",
                variant="secondary"
            )

            run_btn = gr.Button(
                "Run Code",
                variant="primary",
                elem_id="run-btn"
            )

            stop_btn = gr.Button(
                "Stop",
                variant="stop",
                elem_id="stop-btn"
            )

            clear_editor_btn = gr.Button(
                "Clear Editor",
                variant="secondary",
                elem_id="clear-btn"
            )

        download_file = gr.DownloadButton(
            label="Download Python File",
            visible=True
        )

        copy_status = gr.Textbox(
            label="Copy Status",
            visible=False,
            interactive=False
        )

    # ======================================
    # PROGRAM OUTPUT CONSOLE
    # ======================================

    with gr.Group(elem_classes="panel"):

        gr.Markdown(
            "### Program Output Console",
            elem_classes="panel-title"
        )

        console = gr.Textbox(
            label="",
            lines=8,
            max_lines=15,
            interactive=False,
            elem_classes="console-box"
        )

        clear_console_btn = gr.Button(
            "Clear Console",
            variant="secondary",
            elem_id="clear-btn"
        )

    # ======================================
    # GENERATE CODE
    # ======================================

    generate_btn.click(
        fn=generate_code_action,
        inputs=[prompt_box, code_editor],
        outputs=ai_output
    )

    # ======================================
    # EXPLAIN CODE
    # ======================================

    explain_btn.click(
        fn=explain_code_action,
        inputs=[prompt_box, code_editor],
        outputs=ai_output
    )

    # ======================================
    # DEBUG CODE
    # ======================================

    debug_btn.click(
        fn=debug_code_action,
        inputs=[prompt_box, code_editor],
        outputs=ai_output
    )

    # ======================================
    # INSERT AI CODE
    # ======================================

    insert_btn.click(
        fn=insert_code,
        inputs=ai_output,
        outputs=[code_editor, insert_status]
    )

    # ======================================
    # COPY CODE
    # ======================================

    copy_btn.click(
        fn=None,
        inputs=[code_editor],
        outputs=[],
        js="""
        async (code) => {

            const text = typeof code === "string"
                ? code
                : (code?.code || code?.value || "");

            if (!text.trim()) {

                alert("Python editor is empty!");
                return [];
            }

            try {

                await navigator.clipboard.writeText(text);

                alert(
                    "Python code copied successfully!"
                );

            } catch (error) {

                alert(
                    "Copy failed. Use the editor's built-in Copy button."
                );
            }

            return [];
        }
        """
    )

    # ======================================
    # SAVE PYTHON
    # ======================================

    save_btn.click(
        fn=save_python,
        inputs=code_editor,
        outputs=download_file
    )

    # ======================================
    # RUN CODE
    # ======================================

    run_btn.click(
        fn=run_code_action,
        inputs=code_editor,
        outputs=console
    )

    # ======================================
    # STOP CODE
    # ======================================

    stop_btn.click(
        fn=stop_python_code,
        inputs=None,
        outputs=console
    )

    # ======================================
    # CLEAR EDITOR
    # ======================================

    clear_editor_btn.click(
        fn=clear_editor,
        inputs=None,
        outputs=code_editor
    )

    # ======================================
    # CLEAR CONSOLE
    # ======================================

    clear_console_btn.click(
        fn=clear_console,
        inputs=None,
        outputs=console
    )


# ==========================================
# RENDER DEPLOYMENT CONFIGURATION
# ==========================================

if __name__ == "__main__":

    demo.launch(
        server_name="0.0.0.0",
        server_port=int(
            os.environ.get("PORT", 7860)
        )
    )
