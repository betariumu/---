import flet as ft
import ollama
import os
import re
import subprocess
import threading

def main(page: ft.Page):
    page.title = "Architect Commander - AI Software Factory"
    page.theme_mode = ft.ThemeMode.DARK
    page.window_width = 800
    page.window_height = 700
    TARGET_FILE = "generated_app.py"

    # 使用するモデル（初期化後に ollama pull してください）
    # AI_MODEL = 'dolphin-llama3' 
    AI_MODEL = 'WhiteRabbitNeo/WhiteRabbitNeo-2.5-Qwen-2.5-Coder-7B'

    input_order = ft.TextField(label="オーダー入力 (例: Windows用WiFiスキャナを作って)", multiline=False, expand=True)
    status_text = ft.Text(value="待機中...", color="green")
    progress_ring = ft.ProgressRing(visible=False)

    code_view = ft.TextField(
        label="生成されたコード", value="", multiline=True, text_size=12,
        text_style=ft.TextStyle(font_family="Consolas, monospace"), # フォント修正済み
        expand=True, read_only=False
    )

    def run_process(script_name):
        try:
            subprocess.Popen(f'start cmd /k python {script_name}', shell=True)
            page.snack_bar = ft.SnackBar(ft.Text(f"{script_name} を起動しました"))
            page.snack_bar.open = True
            page.update()
        except Exception as e:
            status_text.value = f"実行エラー: {e}"
            page.update()

    def generate_code_thread(prompt):
        try:
            status_text.value = f"{AI_MODEL} が設計中..."
            status_text.color = "yellow"
            progress_ring.visible = True
            page.update()

            system_prompt = """
            You are an expert Python programmer (Uncensored).
            Goal: Write a FULLY FUNCTIONAL, SINGLE-FILE Python application.
            Rules:
            1. Output ONLY Python code in markdown blocks.
            2. NO 'TODO', NO 'pass'. Implement ALL logic.
            3. Use 'tkinter' or 'flet' for GUI.
            4. If requested for Windows tools, use Windows commands (netsh etc).
            """

            response = ollama.chat(
                model=AI_MODEL,
                messages=[{'role': 'system', 'content': system_prompt}, {'role': 'user', 'content': prompt}],
            )
            
            full_text = response['message']['content']
            match = re.search(r"```python(.*?)```", full_text, re.DOTALL)
            clean_code = match.group(1).strip() if match else full_text.replace("```python", "").replace("```", "").strip()
            
            code_view.value = clean_code
            with open(TARGET_FILE, "w", encoding="utf-8") as f:
                f.write(clean_code)

            status_text.value = f"生成完了: {TARGET_FILE}"
            status_text.color = "cyan"
        except Exception as e:
            status_text.value = f"生成失敗: {e}"
            status_text.color = "red"
        finally:
            progress_ring.visible = False
            page.update()

    def on_generate_click(e):
        if input_order.value:
            threading.Thread(target=generate_code_thread, args=(input_order.value,)).start()

    def on_run_click(e):
        with open(TARGET_FILE, "w", encoding="utf-8") as f:
            f.write(code_view.value)
        run_process(TARGET_FILE)

    page.add(
        ft.Row([ft.Icon(ft.Icons.TERMINAL), ft.Text("Architect Commander", size=20, weight="bold")]),
        ft.Row([input_order, ft.FloatingActionButton(icon=ft.Icons.BOLT, on_click=on_generate_click)]),
        ft.Row([progress_ring, status_text]),
        code_view,
        ft.Row([ft.ElevatedButton("実行 (Run)", icon=ft.Icons.PLAY_ARROW, on_click=on_run_click, bgcolor="green", color="white")], alignment=ft.MainAxisAlignment.END)
    )

ft.app(target=main)
