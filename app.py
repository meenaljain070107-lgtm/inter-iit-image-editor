import gradio as gr
import uuid
import json
from PIL import Image, ImageOps
from rembg import remove
from google import genai
from pydantic import BaseModel
from typing import Literal

from edit_tree import EditTree

# --- 1. SETUP ---
# PASTE YOUR API KEY HERE
client = genai.Client(api_key="AIzaSyDpGEhHRUK6_MadsWGalE6NNIEVDEYfrIY")
session_state = {"tree": None, "node_directory": {}}

# --- 2. AI PARSER ---
class EditCommand(BaseModel):
    operation: Literal["remove_background", "color_grading", "inpainting", "unknown"]
    target_region: str | None
    amount: float | None

def parse_command(user_text):
    try:
        response = client.models.generate_content(
            model='gemini-1.5-flash',
            contents=f"You are an image editing assistant. Parse this instruction: {user_text}",
            config={'response_mime_type': 'application/json', 'response_schema': EditCommand},
        )
        return json.loads(response.text)
    except Exception:
        text = user_text.lower()
        if "remove" in text or "background" in text or "isolate" in text:
            return {"operation": "remove_background", "target_region": None, "amount": None}
        elif "black" in text or "white" in text or "gray" in text or "color" in text:
            return {"operation": "color_grading", "target_region": None, "amount": None}
        return {"operation": "unknown", "target_region": None, "amount": None}

# --- 3. TIME TRAVEL LOGIC ---
def jump_time(selected_choice):
    if not selected_choice or session_state["tree"] is None:
        return None
    node_id = selected_choice.split("|")[0].strip()
    target_node = session_state["node_directory"].get(node_id)
    if target_node:
        session_state["tree"].current_node = target_node
        return target_node.image_path
    return None

def process_chat(message, history):
    if session_state["tree"] is None:
        history.append({"role": "user", "content": message})
        history.append({"role": "assistant", "content": "Please upload an image first!"})
        return "", history, None, gr.update()
        
    tree = session_state["tree"]
    operation = parse_command(message).get("operation")
    history.append({"role": "user", "content": message})
    
    if operation == "remove_background":
        new_filename = f"edited_{uuid.uuid4().hex[:6]}.png"
        output_image = remove(Image.open(tree.current_node.image_path))
        output_image.save(new_filename)
        tree.add_edit(new_filename, message, operation)
        response_text = f"Background removed. (Node ID: {tree.current_node.id})"
        
    elif operation == "color_grading":
        new_filename = f"edited_{uuid.uuid4().hex[:6]}.png"
        output_image = ImageOps.grayscale(Image.open(tree.current_node.image_path).convert("RGB"))
        output_image.save(new_filename)
        tree.add_edit(new_filename, message, operation)
        response_text = f"Black and white filter applied. (Node ID: {tree.current_node.id})"
        
    else:
        response_text = "I only know background removal and black & white filters right now."
        history.append({"role": "assistant", "content": response_text})
        return "", history, tree.current_node.image_path, gr.update()

    history.append({"role": "assistant", "content": response_text})
    session_state["node_directory"][tree.current_node.id] = tree.current_node
    
    dropdown_choices = [f"{n_id} | {node.description}" for n_id, node in session_state["node_directory"].items()]
    return "", history, new_filename, gr.update(choices=dropdown_choices, value=f"{tree.current_node.id} | {tree.current_node.description}")

# --- 4. UI LAYOUT ---
custom_css = """
body { background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%); }
.gradio-container { box-shadow: 0 20px 40px rgba(0,0,0,0.08) !important; border-radius: 20px !important; padding: 30px !important; }
"""

def start_session(image_filepath):
    if image_filepath:
        tree = EditTree(image_filepath)
        session_state["tree"] = tree
        session_state["node_directory"] = {tree.current_node.id: tree.current_node}
        initial = f"{tree.current_node.id} | {tree.current_node.description}"
        return "Session started!", gr.update(choices=[initial], value=initial)
    return "Waiting for upload...", gr.update()

with gr.Blocks(theme=gr.themes.Soft(), css=custom_css) as demo:
    gr.Markdown("# 🎨 Conversational AI Image Editor")
    with gr.Row():
        with gr.Column(scale=1):
            image_display = gr.Image(type="filepath", label="Working Canvas")
            history_dropdown = gr.Dropdown(label="🌲 Time Machine", choices=[], interactive=True)
            upload_status = gr.Textbox(label="Status", interactive=False)
            image_display.upload(start_session, inputs=[image_display], outputs=[upload_status, history_dropdown])
            history_dropdown.change(jump_time, inputs=[history_dropdown], outputs=[image_display])
            
        with gr.Column(scale=1):
            chatbot = gr.Chatbot(label="Edit History")
            chat_input = gr.Textbox(placeholder="Type your command...", label="Your Command")
            chat_input.submit(process_chat, inputs=[chat_input, chatbot], outputs=[chat_input, chatbot, image_display, history_dropdown])

if __name__ == "__main__":
    demo.launch()