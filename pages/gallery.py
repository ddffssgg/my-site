from pathlib import Path  # 그림 폴더를 찾을 때 씁니다

import streamlit as st

IMAGES = Path(__file__).parent.parent / "images"  # app.py 옆에 있는 images 폴더

st.set_page_config(page_title="갤러리", page_icon="🖼️", layout="wide")
st.title("🖼️ 갤러리")
st.page_link("app.py", label="첫 화면으로", icon="🏠")


def show(files):
    """그림을 3열로 보여주고, 아래에 파일 이름을 적습니다."""
    columns = st.columns(3)
    for i, file in enumerate(files):
        columns[i % 3].image(str(file), caption=file.stem, width="stretch")


scenes = sorted(IMAGES.glob("*.jpg"))  # 영상의 포스터와 장면
icons = sorted(IMAGES.glob("*.png"))  # 앱에 쓴 그림

if not scenes and not icons:
    st.info("아직 그림이 없어요. images 폴더에 png나 jpg 그림을 넣어 주세요.")
if scenes:
    st.subheader("🎬 영상 '레서판다의 새해'")
    show(scenes)
    st.caption("AI(Google Flow)로 만든 그림입니다.")
if icons:
    st.subheader("🎨 앱에 쓴 그림")
    show(icons)
