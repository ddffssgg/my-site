from pathlib import Path  # 사진 파일이 있는지 확인할 때 씁니다

import streamlit as st  # 웹페이지를 만드는 도구 Streamlit을 불러옵니다

# ===== 내 정보: 따옴표 안의 글자만 바꾸면 됩니다 =====
NAME = "원준"
TITLE = "원준의 코딩 노트"
SLOGAN = "만들면서 배우는 개발자"
INTRO = "웹과 앱을 직접 만들어 보는 대학생입니다. 쉴 때는 음악을 들으며 다음에 만들 것을 떠올립니다."
KEYWORD = "꾸준함, 호기심"
HOBBIES = ["웹사이트 만들기", "음악 듣기", "새로운 앱 써 보기"]
VIDEOS = {  # "영상 이름": "유튜브 주소" (https:// 부터)
    "💻 바이브 코딩": "https://www.youtube.com/watch?v=Nm6YXqfsuoE",
    "🎧 코딩할 때 듣는 음악": "https://www.youtube.com/watch?v=Xc1Le3CSdrM",
}
PROJECTS = {  # "만든 것": "한 줄 설명"
    "📝 미니 블로그": "React 교재를 따라 만들어 본 블로그",
    "✅ 할 일 앱": "모바일 프로그래밍 실습으로 만든 앱",
    "🪪 디지털 명함": "Streamlit으로 만든 이 페이지",
}
LINK_NAME = "Streamlit 구경가기"
LINK_URL = "https://streamlit.io/"  # 내 인스타나 블로그 주소로 바꿔도 됩니다
APPS = [  # (파일, 앱 이름, 한 줄 설명): 앱을 더 만들면 한 줄만 더 적으면 됩니다
    ("pages/menu.py", "🍱 오늘 뭐 먹지?", "점심 메뉴를 대신 골라 줍니다"),
    ("pages/updown.py", "🎋 업다운 게임", "숨은 숫자를 맞혀 보세요"),
    ("pages/my_app.py", "⏰ 마감 알리미", "과제 마감과 오늘 할 분량을 알려 줍니다"),
    ("pages/brain.py", "🧠 두뇌 게임", "딱 10분만 하는 머리 풀기"),
]
HERE = Path(__file__).parent  # app.py가 있는 폴더
PHOTO = HERE / "profile.png"  # app.py와 같은 폴더의 사진
VIDEO = HERE / "my_video.mp4"  # app.py와 같은 폴더의 영상

# 브라우저 탭 제목과 화면 너비를 정합니다
st.set_page_config(page_title=TITLE, page_icon="💻", layout="wide")

# ===== 왼쪽 사이드바: 프로필 =====
with st.sidebar:
    if PHOTO.exists():  # 사진이 있으면 사진을 보여줍니다
        st.image(str(PHOTO), width=200)
    else:  # 사진이 없으면 오류 대신 이모지를 보여줍니다
        st.title("💻")
    st.subheader(NAME)
    st.write(SLOGAN)

# ===== 본문: 2:1 비율의 2열 =====
st.title(TITLE)
left, right = st.columns([2, 1])

with left:
    st.subheader("📌 나는 이런 사람")
    st.write(INTRO)
    st.info(f"**성격 키워드** {KEYWORD}")

    # ----- 추가한 기능: 오늘의 기분 (시작) -----
    st.subheader("🌈 오늘의 기분")
    messages = {  # 기분마다 보여줄 메시지를 짝지어 둡니다
        "별로": "괜찮아요. 오늘은 천천히 해요. ☕",
        "보통": "평범한 하루도 소중해요. 🌿",
        "좋음": "좋은 기운이 여기까지 느껴져요! 😊",
        "최고": "저도 덩달아 기분이 좋아집니다! 🎉",
    }
    mood = st.select_slider("지금 기분을 골라 보세요", options=list(messages), value="보통")
    st.write(messages[mood])  # 고른 기분에 맞는 메시지를 보여줍니다
    # ----- 추가한 기능: 오늘의 기분 (끝) -----

with right:
    st.subheader("🎒 취미")
    for hobby in HOBBIES:  # 취미를 하나씩 목록으로 보여줍니다
        st.write(f"- {hobby}")

    st.subheader("🔗 링크")
    st.link_button(LINK_NAME, LINK_URL)

# ===== 내가 만든 앱: 카드로 한 줄에 나란히 =====
st.subheader("🚀 내가 만든 앱")
for column, (page, name, text) in zip(st.columns(len(APPS)), APPS):
    with column.container(border=True):  # 테두리가 있는 카드로 보여줍니다
        st.write(f"**{name}**")
        st.caption(text)
        if (HERE / page).exists():  # 앱 파일이 있으면 여는 링크를 넣습니다
            st.page_link(page, label="앱 열기", icon="👉")
        else:
            st.info("앱을 준비하고 있어요.")

# ===== 내가 만든 영상 =====
st.subheader("🎬 내가 만든 영상")
if VIDEO.exists():
    st.write("**레서판다의 새해** · 밤새 만들던 것을 끝낸 레서판다가 별을 보고 새해를 맞이하는 이야기")
    st.video(str(VIDEO))
    st.caption("AI(Google Flow)로 만든 영상입니다.")
else:  # 영상 파일이 없으면 오류 대신 안내를 보여줍니다
    st.info("영상을 준비하고 있어요. my_video.mp4를 app.py와 같은 폴더에 넣어 주세요.")
if (HERE / "pages/gallery.py").exists():
    st.page_link("pages/gallery.py", label="포스터와 장면 그림 보러 가기", icon="🖼️")

# ===== 아래쪽: 만들어 본 것 =====
st.subheader("🛠️ 만들어 본 것")
for column, (name, text) in zip(st.columns(len(PROJECTS)), PROJECTS.items()):
    with column.container(border=True):  # 테두리가 있는 카드로 보여줍니다
        st.write(f"**{name}**")
        st.caption(text)

# ===== 아래쪽: 좋아하는 영상 =====
st.subheader("🎬 내가 좋아하는 영상")
for column, (name, url) in zip(st.columns(len(VIDEOS)), VIDEOS.items()):
    with column:  # 영상을 한 칸에 하나씩 나란히 보여줍니다
        st.write(name)
        st.video(url)

# ----- 추가한 기능: 방명록 (시작) -----
st.subheader("💬 방명록")
if "guestbook" not in st.session_state:  # 처음 열었을 때 빈 목록을 만듭니다
    st.session_state.guestbook = []

with st.form("guestbook_form", clear_on_submit=True):
    guest = st.text_input("이름 또는 별명", max_chars=20)
    comment = st.text_input("한마디", max_chars=100)
    if st.form_submit_button("남기기"):  # 버튼을 누르면 실행됩니다
        if guest.strip() and comment.strip():
            st.session_state.guestbook.insert(0, (guest.strip(), comment.strip()))
        else:
            st.warning("이름과 한마디를 모두 써 주세요.")

for guest_name, guest_comment in st.session_state.guestbook:  # 최근 글부터 보여줍니다
    with st.container(border=True):
        st.text(f"{guest_name}: {guest_comment}")
# ----- 추가한 기능: 방명록 (끝) -----
