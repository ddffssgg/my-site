import csv
import io
import math
import uuid
from datetime import date, datetime, timedelta, timezone

import streamlit as st

TODAY = datetime.now(timezone(timedelta(hours=9))).date()  # 한국 시간 기준 오늘
URGENT_DAYS = 3  # 며칠 이하로 남으면 빨간색으로 보여줄지
BASE_HOURS = 2.0  # 걸리는 시간을 따로 안 적었을 때 쓰는 값

# 제목: 메뉴 추천기와 같은 느낌의 간판
st.html("""
<div style="border:3px solid #FB923C; border-radius:24px; padding:22px 20px; text-align:center;
            background:linear-gradient(135deg, #3B2417, #292524); box-shadow:0 0 24px #FB923C55;">
  <div style="font-size:34px;">⏰</div>
  <h1 style="margin:4px 0; padding:0; font-size:42px; font-weight:800; color:#FB923C;">과제 마감 알리미</h1>
  <div style="color:#FAF5EF; font-size:17px;">마감을 자꾸 깜빡하는 대학생을 위해, 급한 과제부터 보여줍니다.</div>
</div>
""")
with st.expander("사용법"):  # 기능 미션: 접었다 펼 수 있는 사용법
    st.write("1. 과목, 할 일, 마감일을 적고 '추가'를 누르세요.\n2. 3일 이하로 남으면 빨간색으로 보여요.\n3. 끝낸 과제는 '완료'를 체크하세요.\n4. 창을 닫기 전에 아래 '저장'을 누르고, 다음에 그 파일을 '불러오기'에 넣으면 이어서 쓸 수 있어요.\n5. 걸리는 시간을 적으면 오늘 얼마나 해야 하는지 나눠서 알려줘요.\n6. '캘린더에 넣기'로 받은 파일을 휴대폰이나 컴퓨터 캘린더에서 열면 마감이 일정으로 들어가요.")

# 다시 실행돼도 남아야 하는 값은 session_state에 둡니다
if "tasks" not in st.session_state:
    st.session_state.tasks = []
    st.session_state.next_id = 0


def set_done(task_id):
    """완료 표시를 켜거나 끕니다."""
    for task in st.session_state.tasks:
        if task["id"] == task_id:
            task["done"] = not task["done"]
    # 마지막 과제까지 끝낸 순간에만 풍선을 띄웁니다
    st.session_state.celebrate = all(task["done"] for task in st.session_state.tasks)


def add_task(subject, work, due, done=False, hours=BASE_HOURS):
    """과제 하나를 목록에 넣습니다."""
    st.session_state.tasks.append({"id": st.session_state.next_id, "subject": subject, "work": work,
                                   "due": due, "done": done, "hours": hours})
    st.session_state.next_id += 1


def to_csv(tasks):
    """목록을 엑셀에서도 열리는 CSV로 바꿉니다. (utf-8-sig라야 한글이 안 깨집니다)"""
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["과목", "할 일", "마감일", "완료", "걸리는 시간"])
    for t in sorted(tasks, key=lambda t: t["due"]):
        writer.writerow([t["subject"], t["work"], t["due"].isoformat(), "O" if t["done"] else "",
                         t.get("hours", BASE_HOURS)])
    return buffer.getvalue().encode("utf-8-sig")


def load_csv():
    """저장해 둔 CSV를 읽어 목록에 넣습니다. 이미 있는 과제는 건너뜁니다."""
    file = st.session_state.task_file
    if file is None:
        return
    try:
        rows = [(r["과목"].strip(), r["할 일"].strip(), date.fromisoformat(r["마감일"].strip()), r["완료"] == "O",
                 min(max(float(r.get("걸리는 시간") or BASE_HOURS), 0.5), 100.0))  # 예전에 저장한 파일에는 이 칸이 없습니다
                for r in csv.DictReader(io.StringIO(file.getvalue().decode("utf-8-sig")))]
    except (KeyError, ValueError, AttributeError):
        st.session_state.load_message = "이 앱에서 저장한 파일이 아니에요. 다른 파일을 골라 주세요."
        return
    have = {(t["subject"], t["work"], t["due"]) for t in st.session_state.tasks}
    new = [r for r in rows if r[:3] not in have]
    for row in new:
        add_task(*row)
    st.session_state.load_message = f"과제 {len(new)}개를 불러왔어요."


def today_minutes(task):
    """걸리는 시간을 마감까지 남은 날로 나눠 오늘 할 분량(분)을 구합니다. 10분 단위로 올립니다."""
    days = max((task["due"] - TODAY).days, 0) + 1  # 오늘도 하루로 셉니다
    return math.ceil(task.get("hours", BASE_HOURS) * 60 / days / 10) * 10


def korean_time(minutes):
    """90 -> 1시간 30분"""
    hour, minute = divmod(minutes, 60)
    return " ".join(([f"{hour}시간"] if hour else []) + ([f"{minute}분"] if minute else []))


def to_calendar(tasks):
    """안 끝낸 과제를 캘린더 앱에서 열 수 있는 파일(.ics)로 바꿉니다. 전날 아침 9시 알림도 넣습니다."""
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//deadline//KO"]
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    for t in tasks:
        if t["done"]:
            continue
        title = f"[마감] {t['subject']} · {t['work']}"
        for mark in "\\;,":  # 캘린더 파일에서 특별한 뜻이 있는 글자
            title = title.replace(mark, "\\" + mark)
        title = "\r\n ".join(title[i:i + 15] for i in range(0, len(title), 15))  # 긴 줄은 나눠 적는 규칙
        lines += ["BEGIN:VEVENT", f"UID:{uuid.uuid4()}@deadline", f"DTSTAMP:{stamp}",
                  f"DTSTART;VALUE=DATE:{t['due']:%Y%m%d}", f"DTEND;VALUE=DATE:{t['due'] + timedelta(days=1):%Y%m%d}",
                  f"SUMMARY:{title}", "BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:내일 과제 마감",
                  "TRIGGER:-PT15H", "END:VALARM", "END:VEVENT"]
    return ("\r\n".join(lines + ["END:VCALENDAR"]) + "\r\n").encode("utf-8")


def remove(task_id):
    """과제 하나를 목록에서 지웁니다."""
    st.session_state.tasks = [t for t in st.session_state.tasks if t["id"] != task_id]


with st.form("task_form", clear_on_submit=True):
    subject = st.text_input("과목", max_chars=20, placeholder="예: 웹프레임워크")
    work = st.text_input("할 일", max_chars=50, placeholder="예: 기말 과제 제출")
    due_col, hour_col = st.columns(2)
    due = due_col.date_input("마감일", value=TODAY)
    hours = hour_col.number_input("걸리는 시간(시간)", min_value=0.5, max_value=100.0, value=BASE_HOURS, step=0.5)
    if st.form_submit_button("추가", type="primary"):
        if subject.strip() and work.strip():
            add_task(subject.strip(), work.strip(), due, hours=hours)
        else:
            st.warning("과목과 할 일을 모두 써 주세요.")

tasks = st.session_state.tasks

# ----- 추가한 기능 2: 완료 체크와 진행률 (시작) -----
if tasks:
    done_count = sum(t["done"] for t in tasks)
    st.progress(done_count / len(tasks), text=f"{len(tasks)}개 중 {done_count}개 완료")
    urgent = [t for t in tasks if not t["done"] and (t["due"] - TODAY).days <= URGENT_DAYS]
    if urgent:
        st.warning(f"급한 과제가 {len(urgent)}개 있어요. 이것부터 해요!")
    if done_count == len(tasks):
        st.success("모두 끝냈어요! 🎉")
        if st.session_state.pop("celebrate", False):
            st.balloons()
else:
    st.info("아직 적은 과제가 없어요. 위에서 하나 추가해 보세요.")
# ----- 추가한 기능 2 (끝) -----

# ----- 추가한 기능 3: 오늘 할 분량 (시작) -----
todo = sorted((t for t in tasks if not t["done"]), key=lambda t: t["due"])
if todo:
    with st.container(border=True):
        st.subheader(f"📌 오늘 할 분량: {korean_time(sum(today_minutes(t) for t in todo))}")
        st.caption("걸리는 시간을 마감까지 남은 날로 나눴어요. 매일 이만큼만 하면 밤새지 않아도 돼요.")
        for t in todo:
            st.text(f"{t['subject']} · {t['work']}: {korean_time(today_minutes(t))}")
# ----- 추가한 기능 3 (끝) -----

# 끝내지 않은 것, 마감이 빠른 것부터 보여줍니다
for task in sorted(tasks, key=lambda t: (t["done"], t["due"])):
    left = (task["due"] - TODAY).days
    dday = "D-day" if left == 0 else f"D-{left}" if left > 0 else f"D+{-left}"
    with st.container(border=True):
        day_col, text_col, button_col = st.columns([1, 3, 1], vertical_alignment="center")
        # ----- 추가한 기능 1: 급한 과제는 빨간색 (시작) -----
        if task["done"]:
            day_col.subheader(":gray[완료]")
        elif left <= URGENT_DAYS:
            day_col.subheader(f":red[{dday}]")
        else:
            day_col.subheader(dday)
        # ----- 추가한 기능 1 (끝) -----
        text_col.text(f"{task['subject']} · {task['work']}")
        text_col.caption(f"마감 {task['due']:%m월 %d일}")
        button_col.checkbox("완료", value=task["done"], key=f"done_{task['id']}",
                            on_change=set_done, args=(task["id"],))
        button_col.button("삭제", key=f"del_{task['id']}", on_click=remove, args=(task["id"],))


def clear_all():
    st.session_state.tasks = []


if tasks:
    # ----- 기능 미션: 목록을 복사할 수 있는 칸 -----
    with st.expander("목록 복사하기"):
        st.code("\n".join(f"{t['due']:%m/%d} {t['subject']} · {t['work']}" + (" (완료)" if t["done"] else "")
                          for t in sorted(tasks, key=lambda t: t["due"])), language=None)
    # ----- 기능 미션: 정말 지울지 한 번 더 묻기 -----
    with st.popover("모두 지우기"):
        st.write("정말 모든 과제를 지울까요? 되돌릴 수 없어요.")
        st.button("네, 모두 지울게요", on_click=clear_all)

# ----- 저장하고 불러오기: 새로고침하면 목록이 지워지므로 파일로 남겨 둡니다 -----
st.divider()
save_col, load_col = st.columns(2)
with save_col:
    st.write("**저장**")
    st.download_button("💾 내 과제 저장", to_csv(tasks), "my_tasks.csv", "text/csv", disabled=not tasks)
    # ----- 추가한 기능 4: 캘린더에 넣기 -----
    st.download_button("📅 캘린더에 넣기", to_calendar(tasks), "my_tasks.ics", "text/calendar", disabled=not todo)
with load_col:
    st.file_uploader("불러오기", type="csv", key="task_file", on_change=load_csv)
if "load_message" in st.session_state:
    st.info(st.session_state.pop("load_message"))
