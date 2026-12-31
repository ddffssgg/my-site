import random
import time

import streamlit as st

# 색 이름: 화면에 칠할 색
COLORS = {"빨강": "#F87171", "파랑": "#60A5FA", "초록": "#4ADE80", "노랑": "#FACC15"}

playing = time.time() < st.session_state.get("br_end", 0)  # 지금 게임 중인지

if playing:  # 게임 중에는 제목을 작게 줄여서 답 버튼이 바로 보이게 합니다
    st.html('<div style="color:#FB923C; font-size:22px; font-weight:800;">🧠 딱 10분 두뇌 게임</div>')
else:  # 제목: 다른 앱과 같은 모양의 간판
    st.html("""
<div style="border:3px solid #FB923C; border-radius:24px; padding:22px 20px; text-align:center;
            background:linear-gradient(135deg, #3B2417, #292524); box-shadow:0 0 24px #FB923C55;">
  <div style="font-size:34px;">🧠</div>
  <h1 style="margin:4px 0; padding:0; font-size:42px; font-weight:800; color:#FB923C;">딱 10분 두뇌 게임</h1>
  <div style="color:#FAF5EF; font-size:17px;">공부하다 머리 식힐 때 한 판! 시간이 되면 저절로 끝나요.</div>
</div>
""")


def number_choices(answer):
    """정답과 헷갈리는 숫자 3개를 섞어 보기 4개를 만듭니다."""
    near = [answer + gap for gap in (-10, -3, -2, -1, 1, 2, 3, 10) if answer + gap >= 0]
    choices = random.sample(near, 3) + [answer]
    random.shuffle(choices)
    return [str(c) for c in choices]


def make_math():
    """암산 문제"""
    a, b = random.randint(12, 89), random.randint(12, 89)
    kind = random.choice("+-×")
    if kind == "+":
        answer = a + b
    elif kind == "-":
        a, b = max(a, b), min(a, b)  # 답이 0보다 작아지지 않게 큰 수를 앞에 둡니다
        answer = a - b
    else:
        a, b = random.randint(11, 19), random.randint(3, 9)
        answer = a * b
    return {"kind": "암산", "ask": "얼마일까요?", "show": f"{a} {kind} {b}", "color": "#FAF5EF",
            "answer": str(answer), "choices": number_choices(answer)}


def make_pattern():
    """규칙 찾기 문제: 일정하게 커지기, 몇 배씩 커지기, 커지는 폭이 늘어나기"""
    start, step = random.randint(1, 9), random.randint(3, 9)
    rule = random.choice(["더하기", "곱하기", "점점 크게"])
    if rule == "더하기":
        numbers = [start + step * i for i in range(5)]
    elif rule == "곱하기":
        times = random.choice([2, 3])
        numbers = [start * times ** i for i in range(5)]
    else:
        numbers = [start + i * (i + 1) // 2 for i in range(5)]
    return {"kind": "규칙 찾기", "ask": "다음에 올 숫자는?", "show": ", ".join(map(str, numbers[:4])) + ", ?",
            "color": "#FAF5EF", "answer": str(numbers[4]), "choices": number_choices(numbers[4])}


def make_color():
    """색깔 문제: 글자를 읽지 말고 색을 봐야 합니다."""
    word, color = random.sample(list(COLORS), 2)
    return {"kind": "색깔", "ask": "글자를 읽지 말고, 무슨 색으로 칠해져 있는지 고르세요!", "show": word,
            "color": COLORS[color], "answer": color, "choices": random.sample(list(COLORS), 4)}


def new_question():
    st.session_state.br_question = random.choice([make_math, make_pattern, make_color])()
    st.session_state.br_number += 1  # 버튼 이름이 문제마다 달라지게 합니다


def start():
    """기록을 비우고 끝나는 시각을 정합니다."""
    st.session_state.br_minutes = st.session_state.br_pick
    st.session_state.br_end = time.time() + st.session_state.br_minutes * 60
    st.session_state.br_log = []  # (문제 종류, 맞았는지)
    st.session_state.br_number = 0
    st.session_state.br_message = ""
    new_question()


def choose(choice):
    """고른 답을 채점하고 다음 문제로 넘어갑니다. 시간이 지났으면 세지 않습니다."""
    if time.time() >= st.session_state.br_end:
        return
    question = st.session_state.br_question
    right = choice == question["answer"]
    st.session_state.br_log.append((question["kind"], right))
    st.session_state.br_message = "⭕ 맞았어요!" if right else f"❌ 정답은 {question['answer']}였어요."
    new_question()


def stop():
    st.session_state.br_end = 0


def streak(log):
    """가장 길게 연속으로 맞힌 개수"""
    best = now = 0
    for _, right in log:
        now = now + 1 if right else 0
        best = max(best, now)
    return best


@st.fragment(run_every=1)
def clock():
    """1초마다 남은 시간을 고쳐 쓰고, 다 되면 게임을 끝냅니다."""
    left = st.session_state.br_end - time.time()
    if left <= 0:
        st.rerun()
    minute, second = divmod(int(left), 60)
    st.progress(min(left / (st.session_state.br_minutes * 60), 1.0), text=f"⏳ 남은 시간 {minute}:{second:02d}")


def start_form(label):
    st.radio("몇 분만 할까요?", [5, 10, 15], index=1, horizontal=True, format_func=lambda m: f"{m}분", key="br_pick")
    st.button(label, type="primary", on_click=start)


if "br_end" not in st.session_state:  # 아직 시작하기 전
    st.write("**암산**, **규칙 찾기**, **색깔 맞히기** 문제가 섞여서 나와요. 시간 안에 많이 맞혀 보세요.")
    start_form("시작")

elif time.time() < st.session_state.br_end:  # 게임 중
    clock_place = st.container()  # 시계 자리만 먼저 잡아 두고, 답 버튼부터 그립니다
    question = st.session_state.br_question
    with st.container(border=True):
        st.caption(question["kind"])
        st.write(question["ask"])
        st.html(f'<div style="text-align:center; font-size:44px; font-weight:800; color:{question["color"]};">'
                f'{question["show"]}</div>')
        st.caption("👇 아래에서 정답을 골라 누르세요")
        for column, choice in zip(st.columns(4), question["choices"]):
            column.button(choice, key=f"br_{st.session_state.br_number}_{choice}", width="stretch",
                          on_click=choose, args=(choice,))
    st.write(st.session_state.br_message)
    log = st.session_state.br_log
    st.write(f"맞힌 문제 **{sum(right for _, right in log)}개** / 푼 문제 {len(log)}개")
    st.button("그만하기", on_click=stop)
    with clock_place:
        clock()

else:  # 시간이 끝났을 때
    log = st.session_state.br_log
    st.success("⏰ 끝! 이제 다시 공부하러 가요.")
    for column, (name, value) in zip(st.columns(3), [("맞힌 문제", f"{sum(r for _, r in log)}개"),
                                                     ("푼 문제", f"{len(log)}개"), ("연속으로 맞힘", f"{streak(log)}개")]):
        column.metric(name, value)
    for kind in ("암산", "규칙 찾기", "색깔"):
        results = [right for k, right in log if k == kind]
        if results:
            st.progress(sum(results) / len(results), text=f"{kind}: {len(results)}개 중 {sum(results)}개")
    with st.expander("한 판 더 하기"):
        start_form("다시 시작")
