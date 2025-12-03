import streamlit as st
import json
import os

# 로컬 JSON 파일에서 스토리보드 내용 불러오기
def load_storybook_data(file_path):
    """
    지정된 경로의 JSON 파일을 읽어 스토리보드 데이터를 반환합니다.
    """
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)

# --- 1. 데이터 로드 ---
try:
    PAGES = load_storybook_data("./storybook_data.json")
    
    # 각 페이지 딕셔너리에 필요한 키가 있는지 확인
    for scene in PAGES:
        if "image_prompt_en" not in scene or "local_image_path" not in scene:
            st.error("오류: JSON 파일의 각 장면에 'image_prompt_en' 또는 'local_image_path' 키가 없습니다. JSON 구조를 확인해 주세요.")
            st.stop()

except FileNotFoundError:
    st.error("오류: 'storybook_data.json' 파일을 찾을 수 없습니다. 파일을 생성하고 스크립트와 같은 위치에 저장해 주세요.")
    st.stop()
except json.JSONDecodeError:
    st.error("오류: 'storybook_data.json' 파일의 형식이 올바르지 않습니다. JSON 형식을 확인해 주세요.")
    st.stop()

# --- 2. Streamlit 앱 UI 구성 ---
st.set_page_config(page_title="햄릿 스토리보드", page_icon="📖", layout="wide")

if 'page_number' not in st.session_state:
    st.session_state.page_number = 0

def go_next_page():
    st.session_state.page_number += 1
def go_previous_page():
    st.session_state.page_number -= 1

# CSS를 활용한 책 레이아웃 스타일링
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Do+Hyeon&display=swap');

    body {
        background-color: #f5f5dc;
    }
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    .storybook-container {
        width: 100%;
        max-width: 1400px;
        margin: auto;
        padding: 20px;
        border: 1px solid #d3d3d3;
        border-radius: 10px;
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
        background-color: #ffffff;
        display: flex;
        justify-content: center;
        align-items: stretch;
    }
    .left-page, .right-page {
        padding: 2rem;
        border-radius: 8px;
        background: #fafafa;
        box-shadow: inset 0 0 10px rgba(0,0,0,0.05);
        border: 1px solid #e0e0e0;
        min-height: 400px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        overflow: hidden;
    }
    .left-page {
        border-right: none;
    }
    .right-page {
        border-left: none;
    }
    .stImage img {
        border-radius: 8px;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        object-fit: contain;
        max-height: 100%;
        max-width: 100%;
        width: auto;
        height: auto;
    }
    .storybook-text {
        font-family: 'Do Hyeon', sans-serif;
        font-size: 1.25em;
        line-height: 1.8;
        color: #333;
    }
    .stButton > button {
        border-radius: 20px;
        background-color: #4CAF50;
        color: white;
        font-weight: bold;
    }
    .stButton > button:hover {
        background-color: #45a049;
    }
</style>
""", unsafe_allow_html=True)

# 페이지 데이터를 가져옵니다.
if st.session_state.page_number >= len(PAGES) or st.session_state.page_number < 0:
    st.session_state.page_number = 0
page_data = PAGES[st.session_state.page_number]

st.title("📖 햄릿 스토리보드")

with st.container():
    st.markdown('<div class="storybook-container">', unsafe_allow_html=True)

    col1, col2 = st.columns(2, gap="medium")

    with col1:
        st.markdown('<div class="left-page">', unsafe_allow_html=True)
        try:
            st.image(page_data["local_image_path"], use_container_width=True)
        except FileNotFoundError:
            st.warning(f"경고: 이미지 파일 '{page_data['local_image_path']}'을(를) 찾을 수 없습니다. 경로를 확인해 주세요.")
        except Exception as e:
            st.warning(f"이미지 로딩 중 오류가 발생했습니다: {e}")
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="right-page">', unsafe_allow_html=True)
        st.markdown(f"<p class='storybook-text'>{page_data['image_prompt_en']}</p>", unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

st.divider()

# 네비게이션 버튼을 하단 중앙에 배치합니다.
prev_col, _, next_col = st.columns([1, 8, 1])
if st.session_state.page_number > 0:
    prev_col.button("⬅️ 이전 쪽", on_click=go_previous_page, use_container_width=True)
if st.session_state.page_number < len(PAGES) - 1:
    next_col.button("다음 쪽 ➡️", on_click=go_next_page, use_container_width=True)