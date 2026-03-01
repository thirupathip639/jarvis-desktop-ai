import base64
from io import BytesIO
from PIL import ImageGrab
from google import genai
from config import GEMINI_API_KEY

client = genai.Client(api_key=GEMINI_API_KEY)

class VisionModule:
    def _capture_screenshot(self):
        screenshot = ImageGrab.grab()
        buffer = BytesIO()
        screenshot.save(buffer, format="PNG")
        buffer.seek(0)
        return buffer.read()

    def _ask_gemini(self, prompt, image_bytes):
        try:
            from google.genai import types
            response = client.models.generate_content(
                model="gemini-2.0-flash",
                contents=[
                    types.Part.from_bytes(data=image_bytes, mime_type="image/png"),
                    prompt
                ]
            )
            return response.text
        except Exception as e:
            return f"Vision error: {str(e)}"

    def analyze_screen(self):
        image_bytes = self._capture_screenshot()
        prompt = "You are J.A.R.V.I.S. Describe what is on the screen in 2-3 sentences. Address the user as 'sir'."
        return {"status": "ok", "mode": "general", "description": self._ask_gemini(prompt, image_bytes)}

    def analyze_for_errors(self):
        image_bytes = self._capture_screenshot()
        prompt = "You are J.A.R.V.I.S. Identify any errors or warnings on screen and suggest fixes. Address the user as 'sir'."
        return {"status": "ok", "mode": "errors", "description": self._ask_gemini(prompt, image_bytes)}

    def describe_active_window(self):
        image_bytes = self._capture_screenshot()
        prompt = "You are J.A.R.V.I.S. What application is open and what is the user doing? Be brief. Address the user as 'sir'."
        return {"status": "ok", "mode": "window", "description": self._ask_gemini(prompt, image_bytes)}