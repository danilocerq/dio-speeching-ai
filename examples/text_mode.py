"""
Modo texto — útil para testar sem microfone.
Você digita a pergunta e ouve a resposta em voz.
"""
import os
import subprocess
import tempfile
import sounddevice as sd
import soundfile as sf
from groq import Groq
from gtts import gTTS
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

LLM_MODEL = "openai/gpt-oss-120b"


def chat(user_message: str) -> str:
    response = client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": "Você é um assistente prestativo. Responda em português."},
            {"role": "user", "content": user_message},
        ],
    )
    return response.choices[0].message.content


def speak(text: str, lang: str = "pt") -> None:
    tts = gTTS(text=text, lang=lang)
    tmp = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False)
    tmp.close()
    tts.save(tmp.name)

    # Converte mp3 para wav e toca com sounddevice
    wav_path = tmp.name.replace(".mp3", ".wav")
    subprocess.run(["ffmpeg", "-y", "-i", tmp.name, wav_path],
                   capture_output=True, check=True)
    data, samplerate = sf.read(wav_path)
    sd.play(data, samplerate)
    sd.wait()

    os.unlink(tmp.name)
    os.unlink(wav_path)


if __name__ == "__main__":
    print("💬 Modo texto — digite sua pergunta (Ctrl+C para sair)\n")
    while True:
        try:
            question = input("Você: ").strip()
            if not question:
                continue
            answer = chat(question)
            print(f"🤖 Resposta: {answer}")
            speak(answer)
        except KeyboardInterrupt:
            print("\n👋 Até mais!")
            break
