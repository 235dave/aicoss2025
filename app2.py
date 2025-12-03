import streamlit as st
import json
import os
import base64

# ✅ Streamlit 페이지 설정
st.set_page_config(
    page_title="LIVE STORY", page_icon="🗡️", initial_sidebar_state="collapsed"
)

# ✅ CSS 적용 함수
@st.cache_resource
def local_css(file_name):
    if os.path.exists(file_name):
        with open(file_name) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    else:
        st.warning(f"CSS file not found: {file_name}")

# ✅ CSS 불러오기
local_css("style.css")

# ✅ 세션 초기화
if "page_index" not in st.session_state:
    st.session_state.page_index = 0
if "bgm_playing" not in st.session_state:
    st.session_state.bgm_playing = True

# ✅ 스토리 데이터 로드
try:
    with open("storyboard.json", "r", encoding="utf-8") as f:
        storyboard_data = json.load(f)
    total_scenes = len(storyboard_data["scenes"])
    if total_scenes == 0:
        st.error("storyboard.json contains no scenes.")
        st.stop()
except FileNotFoundError:
    st.error("storyboard.json 파일을 찾을 수 없습니다. 파일을 생성해주세요.")
    st.stop()

# ✅ 현재 씬 정보
current_scene = storyboard_data["scenes"][st.session_state.page_index]
intro_text = current_scene["description"]
image_path = f"generated_images/scene{current_scene['scene_number']}.png"
voice_path = f"generated_voice/scene_{current_scene['scene_number']}.wav"
bgm_path = f"generated_music/scene_{current_scene['scene_number']}_music.mp3"

# ✅ 필수 폴더 체크
for folder in ["generated_images", "generated_voice", "generated_music"]:
    if not os.path.isdir(folder):
        st.error(f"{folder} 폴더를 생성하고 파일을 넣어주세요.")
        st.stop()

# ✅ 페이지 이동 함수
def next_page():
    if st.session_state.page_index < total_scenes - 1:
        st.session_state.page_index += 1

def prev_page():
    if st.session_state.page_index > 0:
        st.session_state.page_index -= 1

# ✅ BGM 토글 함수
def toggle_bgm():
    st.session_state.bgm_playing = not st.session_state.bgm_playing

# ✅ UI 레이아웃
# st.subheader("| Live Book")

st.markdown('<h3 style="color: white;">| Live Book</h3>', unsafe_allow_html=True)
col1, col2 = st.columns(2, gap="small")

# ✅ 왼쪽 페이지 (이미지)
with col1:
    if os.path.exists(image_path):
        with open(image_path, "rb") as image_file:
            encoded_image = base64.b64encode(image_file.read()).decode("utf-8")
        image_data_url = f"data:image/png;base64,{encoded_image}"

        st.markdown(
            f"""
            <div style="
                background-color: #f8f0e3; 
                padding: 20px; 
                border-right: 5px solid #a0522d; 
                border-radius: 5px 0 0 5px; 
                box-shadow: -2px 2px 10px rgba(0,0,0,0.3); 
                width: 100%;
                height: 400px;
                display: flex;
                justify-content: center;
                align-items: center;
                overflow: hidden;
            ">
                <img src="{image_data_url}" style="max-width: 100%; max-height: 100%; object-fit: contain;">
            </div>
            """,
            unsafe_allow_html=True
        )
    else:
        st.error(f"이미지 파일을 찾을 수 없습니다: {image_path}")

# ✅ 오른쪽 페이지 (텍스트)
with col2:
    st.markdown(
        f"""
        <div style="
            background-color: #f8f0e3; 
            color: #4b3832; 
            font-family: 'Times New Roman', Times, serif; 
            padding: 20px; 
            border-left: 5px solid #a0522d; 
            border-radius: 0 5px 5px 0; 
            box-shadow: 2px 2px 10px rgba(0,0,0,0.3); 
            line-height: 1.6; 
            height: 400px;
            display: flex;
            flex-direction: column;
            justify-content: center;
            text-align: justify;
            margin-bottom: 20px;
        ">
            <p>{intro_text}</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    voice_col, bgm_col = st.columns([6, 1])
    
    with voice_col:
        if os.path.exists(voice_path):
            st.audio(voice_path, format="audio/wav")
        else:
            st.warning("Voice file not found.")
            
    with bgm_col:
        st.button("🔊" if st.session_state.bgm_playing else "🔇", on_click=toggle_bgm, key="bgm_toggle_button")
        if st.session_state.bgm_playing and os.path.exists(bgm_path):
            with open(bgm_path, "rb") as audio_file:
                audio_bytes = audio_file.read()
                audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')
            
            st.markdown(
                f"""
                <audio autoplay loop style="display:none;">
                    <source src="data:audio/mpeg;base64,{audio_base64}" type="audio/mpeg">
                </audio>
                """,
                unsafe_allow_html=True
            )

# ✅ 페이지 네비게이션 & 번호 표시
st.markdown("---")
button_col1, button_col2, page_info_col = st.columns([1, 1, 2], gap="small")

with button_col1:
    st.button("⬅ 이전 페이지", on_click=prev_page, disabled=(st.session_state.page_index == 0), use_container_width=True)

with button_col2:
    st.button("다음 페이지 ➡", on_click=next_page, disabled=(st.session_state.page_index == total_scenes - 1), use_container_width=True)

with page_info_col:
    st.markdown(f"<p style='text-align:right; font-size:14px;'>페이지 {st.session_state.page_index + 1} / {total_scenes}</p>", unsafe_allow_html=True)

# ✅ 버튼 스타일
st.markdown(
    """
    <style>
    div.stButton > button {
        background-color: #a0522d;
        color: #f8f0e3;
        border-radius: 5px;
        padding: 8px 16px;
        font-family: 'Times New Roman', Times, serif;
    }
    div.stButton > button:hover {
        background-color: #8b4513;
    }
    div.stButton > button:disabled {
        background-color: #d3d3d3;
        color: #808080;
        cursor: not-allowed;
    }
    </style>
    """,
    unsafe_allow_html=True
)
