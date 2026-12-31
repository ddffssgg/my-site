import random
from pathlib import Path

import streamlit as st

IMAGES = Path(__file__).parent.parent / "images"  # 레서판다 그림이 있는 폴더
# 난이도: (가장 큰 숫자, 기회)
LEVELS = {"쉬움": (50, 8), "보통": (100, 7), "어려움": (500, 9)}

# 정답을 맞혔을 때 나오는 박수 (손뼉이 커졌다 작아졌다 합니다)
CLAP = """
<style>
@keyframes clap { 0%, 100% { transform: scale(1) rotate(-8deg); } 50% { transform: scale(1.35) rotate(8deg); } }
.clap span { display: inline-block; font-size: 44px; margin: 6px; animation: clap .45s ease-in-out 8; }
</style>
<div class="clap"><span>👏</span><span>👏</span><span>👏</span><span>👏</span><span>👏</span></div>
"""


def new_game(level):
    """정답을 새로 정하고 기록을 비웁니다."""
    st.session_state.ud_level = level
    st.session_state.ud_answer = random.randint(1, LEVELS[level][0])
    st.session_state.ud_log = []  # (입력한 숫자, 힌트)


# 제목: 메뉴 추천기, 과제 마감 알리미와 같은 모양의 간판
st.html("""
<div style="border:3px solid #FB923C; border-radius:24px; padding:22px 20px; text-align:center;
            background:linear-gradient(135deg, #3B2417, #292524); box-shadow:0 0 24px #FB923C55;">
  <div style="font-size:34px;">🎋</div>
  <h1 style="margin:4px 0; padding:0; font-size:42px; font-weight:800; color:#FB923C;">레서판다의 업다운 게임</h1>
  <div style="color:#FAF5EF; font-size:17px;">숨겨 둔 대나무가 몇 개인지 맞혀 보세요!</div>
</div>
""")
level = st.radio("난이도", list(LEVELS), index=1, horizontal=True)
max_number, max_tries = LEVELS[level]

if "ud_best" not in st.session_state:
    st.session_state.ud_best = {}  # 난이도별 최고 기록
if st.session_state.get("ud_level") != level:  # 처음이거나 난이도를 바꿨을 때
    new_game(level)

log = st.session_state.ud_log
st.write(f"레서판다가 대나무를 1개부터 {max_number}개 사이로 숨겼어요. 몇 개인지 {max_tries}번 안에 맞혀 보세요.")


def how_close(guess):
    """정답과 얼마나 가까운지 온도로 알려줍니다."""
    gap = abs(guess - st.session_state.ud_answer) / max_number
    if gap <= 0.05:
        return "🔥 앗 뜨거워! 아주 가까워요"
    if gap <= 0.15:
        return "♨️ 따뜻해요. 가까워지고 있어요"
    return "❄️ 추워요. 아직 멀었어요"


def grade(tries):
    """몇 번 만에 맞혔는지에 따라 칭호와 칭찬을 정합니다."""
    if tries <= max_tries // 2:
        return "🥇 대나무 탐정", "이렇게 빨리 찾다니! 레서판다가 깜짝 놀랐어요."
    if tries < max_tries:
        return "🥈 숲속 탐험가", "침착하게 잘 찾았어요. 다음엔 더 빨리 찾아볼까요?"
    return "🥉 아슬아슬 생존자", "마지막 기회에 성공! 심장이 쫄깃했죠?"


def is_over():
    return bool(log) and (log[-1][1] == "정답" or len(log) >= max_tries)


# 마지막 힌트에 맞는 레서판다 그림을 고릅니다
def panda():
    if not log:
        return "panda_hide"
    hint = log[-1][1]
    if hint == "정답":
        return "panda_win"
    if len(log) >= max_tries:
        return "panda_lose"
    return "panda_up" if hint.startswith("UP") else "panda_down"


picture_col, game_col = st.columns([2, 3], vertical_alignment="center")
picture_spot = picture_col.empty()  # 힌트가 정해진 다음 그림을 넣을 자리

if not is_over():
    with game_col.form("ud_form", clear_on_submit=True):
        guess = st.number_input("숫자", 1, max_number, value=None, step=1)
        submitted = st.form_submit_button("확인")
    if submitted:
        if guess is None:
            st.warning("숫자를 먼저 입력해 주세요.")
        else:
            answer = st.session_state.ud_answer
            hint = "정답" if guess == answer else "UP ⬆️" if guess < answer else "DOWN ⬇️"
            log.append((guess, hint))
            if hint == "정답":
                best = st.session_state.ud_best.get(level)
                st.session_state.ud_best[level] = min(best or len(log), len(log))
                st.session_state.ud_balloons = True
            if is_over():
                st.rerun()  # 끝나면 입력칸을 치우고 결과를 보여줍니다

picture = IMAGES / f"{panda()}.png"
if picture.exists():
    picture_spot.image(str(picture))

if is_over():
    if log[-1][1] == "정답":
        rank, praise = grade(len(log))
        st.success(f"정답! 대나무 {st.session_state.ud_answer}개를 {len(log)}번 만에 찾았어요. 🐾")
        st.subheader(rank)
        st.write(praise)
        st.html(CLAP)
        if st.session_state.pop("ud_balloons", False):
            st.balloons()
    else:
        st.error(f"기회를 다 썼어요. 대나무는 {st.session_state.ud_answer}개였습니다.")
elif log:
    direction = "더 높습니다! ⬆️" if log[-1][1].startswith("UP") else "더 낮습니다! ⬇️"
    st.subheader(f"{log[-1][0]}보다 {direction}")
    st.write(how_close(log[-1][0]))
    # 지금까지의 힌트로 남은 범위를 계산합니다
    low = max([n + 1 for n, hint in log if hint.startswith("UP")], default=1)
    high = min([n - 1 for n, hint in log if hint.startswith("DOWN")], default=max_number)
    st.write(f"지금 남은 범위: **{low} ~ {high}**")

st.write("남은 기회: " + ("❤️" * (max_tries - len(log)) or "없음"))
if log:
    st.write("기록: " + ", ".join(f"{number} {hint}" for number, hint in log))
if level in st.session_state.ud_best:
    st.caption(f"{level} 최고 기록: {st.session_state.ud_best[level]}번")

st.button("다시 하기", on_click=new_game, args=(level,))
