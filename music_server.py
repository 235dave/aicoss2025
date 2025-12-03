import torch
from transformers import AutoProcessor, MusicgenForConditionalGeneration
from flask import Flask, request, jsonify, send_file
import scipy.io.wavfile
import io

# Flask 앱 초기화
app = Flask(__name__)

# --- 1. 모델 로드 (서버 시작 시 한 번만 실행) ---
# GPU 사용 가능 여부 확인 및 설정
device = "cuda:0" if torch.cuda.is_available() else "cpu"
print(f"Loading model on device: {device}")

# 모델과 프로세서 로드
processor = AutoProcessor.from_pretrained("facebook/musicgen-small")
model = MusicgenForConditionalGeneration.from_pretrained("facebook/musicgen-small").to(device)

@app.route("/generate_music", methods=["POST"])
def generate_music():
    try:
        data = request.get_json()
        if not data or "text" not in data or "duration" not in data:
            return jsonify({"error": "Invalid request. 'text' and 'duration' are required."}), 400

        text_input = data["text"]
        duration = int(data["duration"])
        
        # --- 2. 텍스트 프롬프트 처리 ---
        # 텍스트를 모델이 이해할 수 있는 입력 형식으로 변환
        inputs = processor(
            text=text_input,
            padding=True,
            return_tensors="pt"
        ).to(device)

        # --- 3. 음악 생성 ---
        # 모델을 사용해 음악 데이터 생성 (추론)
        audio_values = model.generate(
            **inputs, 
            max_new_tokens=int(256 * duration / 5.14) # 5.14초당 256토큰 기준
        )

        # --- 4. WAV 파일로 변환 및 전송 준비 ---
        sampling_rate = model.config.audio_encoder.sampling_rate
        audio_data = audio_values[0, 0].cpu().numpy()

        # 메모리 상에서 WAV 파일 생성
        buffer = io.BytesIO()
        scipy.io.wavfile.write(buffer, rate=sampling_rate, data=audio_data)
        buffer.seek(0)
        
        # 클라이언트에 파일 전송
        return send_file(buffer, mimetype="audio/wav", as_attachment=True, download_name="generated_music.wav")

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000) # 외부 접속 허용을 위해 host='0.0.0.0' 설정