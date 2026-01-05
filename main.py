import threading
import sys
import wave

try:
    import pyaudio
    import numpy as np
    import matplotlib.pyplot as plt
    import speech_recognition as sr
    from speech_recognition import AudioData
except ImportError as e:
    print(f"Missing library: {e.name}")
    print("\nInstall:")
    print("pip install SpeechRecognition pyaudio numpy matplotlib")
    sys.exit(1)

RATE = 16000
CHUNK = 1024
CHANNELS = 1
FORMAT = pyaudio.paInt16

stop_event = threading.Event()

def wait_for_enter():
    input()
    stop_event.set()

def record_audio():
    stop_event.clear()
    p = pyaudio.PyAudio()

    stream = p.open(
        format=FORMAT,
        channels=CHANNELS,
        rate=RATE,
        input=True,
        frames_per_buffer=CHUNK
    )

    frames = []

    print("\n🎙️ Recording... Press Enter to stop.")
    threading.Thread(target=wait_for_enter, daemon=True).start()

    print("Recording", end="", flush=True)
    while not stop_event.is_set():
        frames.append(stream.read(CHUNK, exception_on_overflow=False))
        print(".", end="", flush=True)

    print(" done")

    stream.stop_stream()
    stream.close()
    p.terminate()

    return b"".join(frames)

def save_wav(data, filename="speech.wav"):
    with wave.open(filename, "wb") as wf:
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(pyaudio.PyAudio().get_sample_size(FORMAT))
        wf.setframerate(RATE)
        wf.writeframes(data)

def transcribe(data):
    recognizer = sr.Recognizer()
    audio = AudioData(data, RATE, 2)
    try:
        return recognizer.recognize_google(audio)
    except:
        return "[Could not transcribe]"

def plot_waveform(data):
    samples = np.frombuffer(data, dtype=np.int16)
    time = np.linspace(0, len(samples) / RATE, len(samples))

    plt.figure(figsize=(10, 4))
    plt.plot(time, samples)
    plt.title("Voice Waveform")
    plt.xlabel("Time (seconds)")
    plt.ylabel("Amplitude")
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.show()

def main():
    print("=" * 40)
    print("🎧 SAY AND SEE")
    print("=" * 40)

    audio_data = record_audio()

    save_wav(audio_data)
    print("💾 Saved as speech.wav")

    text = transcribe(audio_data)
    print("\n📝 Transcription:")
    print(text)

    with open("speech.txt", "w", encoding="utf-8") as f:
        f.write(text)

    print("💾 Saved as speech.txt")

    plot_waveform(audio_data)

if __name__ == "__main__":
    main()
