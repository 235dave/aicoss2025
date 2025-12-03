import time
import json
import requests
import uuid
import paramiko
from scp import SCPClient
import os

# --- 1. 사용자 설정 영역 ---
# (이전과 동일)
COMFYUI_SERVER_ADDRESS = "http://155.230.135.132:8989"
SSH_HOST = "155.230.135.132"
SSH_PORT = 10000
SSH_USER = "jn_hack01"
SSH_PASS = "02Aug#1600#n"
REMOTE_OUTPUT_DIR = f"/abr/{SSH_USER}/ComfyUI/output"
LOCAL_DOWNLOAD_PATH = "./generated_images"
API_WORKFLOW_FILE = "./dinosaur.json"

# --- 2. 이미지 생성을 위한 상세 설정 ---
# (이전과 동일)
positive_prompt = "A dramatic, cinematic shot of a lone tiger standing on a desolate alien earth, two moons in the sky"
negative_prompt = "text, watermark, blurry, low quality, cartoon"

# --- 메인 로직 ---
if __name__ == "__main__":
    # --- 단계 1: API로 이미지 생성 요청 ---
    try:
        print("✅ 1. 워크플로우 파일을 읽고 프롬프트를 수정합니다.")
        with open(API_WORKFLOW_FILE, 'r', encoding='utf-8') as f:
            prompt_workflow = json.load(f)
        
        # (이하 프롬프트 수정 로직은 동일)
        pos_prompt_id = '6' 
        neg_prompt_id = '7'
        prompt_workflow[pos_prompt_id]["inputs"]["text"] = positive_prompt
        prompt_workflow[neg_prompt_id]["inputs"]["text"] = negative_prompt
        print(f"   - 긍정 프롬프트: {positive_prompt}")

        client_id = str(uuid.uuid4())
        api_payload = {"prompt": prompt_workflow, "client_id": client_id}

        print(f"\n🚀 2. ComfyUI API에 이미지 생성을 요청합니다... (주소: {COMFYUI_SERVER_ADDRESS})")
        response = requests.post(f"{COMFYUI_SERVER_ADDRESS}/prompt", json=api_payload)
        response.raise_for_status()
        print("   - 생성 요청 성공! 서버가 이미지를 만드는 중입니다.")

    except Exception as e:
        print(f"\n💥 API 요청 실패: {e}")
        exit()

    # --- 단계 2: SSH로 서버에 접속하여 파일 다운로드 ---
    ssh_client = None
    try:
        wait_time = 20
        print(f"\n⏳ 3. 이미지 생성을 위해 {wait_time}초 동안 기다립니다...")
        time.sleep(wait_time)
        
        print(f"📁 4. SSH로 서버에 접속하여 새로 생성된 파일을 찾습니다...")
        ssh_client = paramiko.SSHClient()
        ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh_client.connect(hostname=SSH_HOST, port=SSH_PORT, username=SSH_USER, password=SSH_PASS)

        stdin, stdout, stderr = ssh_client.exec_command(f"ls -t {REMOTE_OUTPUT_DIR} | head -n 1")
        newest_file = stdout.read().decode().strip()

        if not newest_file:
            raise Exception("Output 폴더에서 생성된 파일을 찾을 수 없습니다.")
        
        print(f"   - 발견된 최신 파일: {newest_file}")
        
        # --- ⭐️ 문제 해결 부분 ⭐️ ---
        # os.path.join 대신, f-string을 사용해 강제로 '/' 구분자를 사용합니다.
        remote_path = f"{REMOTE_OUTPUT_DIR}/{newest_file}"
        # ---------------------------

        os.makedirs(LOCAL_DOWNLOAD_PATH, exist_ok=True)

        print(f"📥 5. 파일을 로컬 PC로 다운로드합니다...")
        with SCPClient(ssh_client.get_transport()) as scp:
            scp.get(remote_path, local_path=LOCAL_DOWNLOAD_PATH)

        local_file_path = os.path.join(LOCAL_DOWNLOAD_PATH, newest_file)
        print(f"\n🎉 다운로드 완료! -> {local_file_path}")

    except Exception as e:
        print(f"\n💥 파일 다운로드 실패: {e}")
        print("   - SSH 정보가 올바른지, 서버에 파일이 정상적으로 생성되었는지 확인하세요.")
        
    finally:
        if ssh_client:
            ssh_client.close()
            print("🔌 SSH 연결을 종료합니다.")