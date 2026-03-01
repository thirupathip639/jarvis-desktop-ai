import threading
import queue
import numpy as np
import sounddevice as sd
import speech_recognition as sr
import requests
import io
import wave

class WakeWordListener:
    def __init__(self, wake_word="jarvis", host="http://localhost:5000"):
        self.wake_word = wake_word.lower()
        self.host = host
        self.recognizer = sr.Recognizer()
        self.running = False
        self.sample_rate = 16000
        self.channels = 1

    def _record_audio(self, duration=5):
        """Record audio using sounddevice."""
        recording = sd.rec(
            int(duration * self.sample_rate),
            samplerate=self.sample_rate,
            channels=self.channels,
            dtype='int16'
        )
        sd.wait()
        return recording

    def _audio_to_sr(self, recording):
        """Convert sounddevice recording to SpeechRecognition AudioData."""
        buffer = io.BytesIO()
        with wave.open(buffer, 'wb') as wf:
            wf.setnchannels(self.channels)
            wf.setsampwidth(2)
            wf.setframerate(self.sample_rate)
            wf.writeframes(recording.tobytes())
        buffer.seek(0)
        with sr.AudioFile(buffer) as source:
            audio = self.recognizer.record(source)
        return audio

    def _listen_loop(self):
        print(f"[JARVIS] Wake word listener active — say '{self.wake_word}' to activate!")
        while self.running:
            try:
                print("[JARVIS] Listening...")
                recording = self._record_audio(duration=4)
                audio = self._audio_to_sr(recording)
                text = self.recognizer.recognize_google(audio).lower()
                print(f"[JARVIS] Heard: {text}")
                if self.wake_word in text:
                    print("[JARVIS] Wake word detected!")
                    command = text.split(self.wake_word, 1)[-1].strip()
                    if command:
                        self._send_command(command)
            except sr.UnknownValueError:
                pass
            except Exception as e:
                print(f"[JARVIS] Listener error: {e}")

    def _send_command(self, command):
        try:
            response = requests.post(
                f"{self.host}/api/command",
                json={"command": command},
                timeout=10
            )
            data = response.json()
            print(f"[JARVIS] Response: {data}")
        except Exception as e:
            print(f"[JARVIS] Command error: {e}")

    def start(self):
        self.running = True
        thread = threading.Thread(target=self._listen_loop, daemon=True)
        thread.start()

    def stop(self):
        self.running = False
