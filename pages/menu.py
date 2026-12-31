import random  # 무작위로 고를 때 씁니다
from pathlib import Path  # 그림 파일의 위치를 찾을 때 씁니다
from urllib.parse import quote  # 한글을 주소에 넣을 수 있게 바꿔 줍니다

import streamlit as st

# 종류별 메뉴: "이름": (가격, 그림 파일 이름). 메뉴를 바꾸려면 여기만 고치면 됩니다
MENUS = {
    "한식": {"제육볶음": (9000, "jeyuk"), "김치찌개": (8500, "kimchijjigae"), "비빔밥": (9000, "bibimbap"),
           "불고기": (11000, "bulgogi"), "삼계탕": (15000, "samgyetang")},
    "중식": {"짜장면": (7000, "jjajang"), "짬뽕": (9000, "jjamppong"), "볶음밥": (8500, "bokkeumbap"),
           "마라탕": (12000, "maratang"), "만두": (6000, "mandu")},
    "일식": {"돈카츠": (11000, "donkatsu"), "라멘": (10000, "ramen"), "초밥": (14000, "sushi"),
           "규동": (9000, "gyudon"), "새우튀김": (10000, "ebi")},
    "양식": {"파스타": (12000, "pasta"), "피자": (13000, "pizza"), "햄버거": (8000, "burger"),
           "샌드위치": (7000, "sandwich"), "샐러드": (9000, "salad")},
    "분식": {"떡볶이": (5000, "tteokbokki"), "김밥": (4000, "gimbap"), "라면": (4500, "ramyeon"),
           "순대": (5000, "sundae"), "핫도그": (3500, "hotdog")},
}
IMAGES = Path(__file__).parent.parent / "images"  # my_site 안의 images 폴더


# 제목: 주황색 테두리와 그러데이션 글자로 꾸민 간판
st.html("""
<div style="border:3px solid #FB923C; border-radius:24px; padding:26px 20px; text-align:center;
            background:linear-gradient(135deg, #3B2417, #292524); box-shadow:0 0 24px #FB923C55;">
  <div style="font-size:34px; letter-spacing:10px;">🍜🍕🍱🍣🍔</div>
  <h1 style="margin:6px 0; padding:0; font-size:46px; font-weight:800;
             background:linear-gradient(90deg, #FDBA74, #FB923C, #FDE68A);
             -webkit-background-clip:text; background-clip:text; color:transparent;">오늘 뭐 먹지?</h1>
  <div style="color:#FAF5EF; font-size:17px;">고민은 그만! 종류와 예산만 정하면 대신 골라 드려요.</div>
</div>
""")

# 다시 실행돼도 남아야 하는 값은 session_state에 둡니다
if "menu_picks" not in st.session_state:
    st.session_state.menu_picks = []  # (종류, 메뉴 이름)

kind = st.selectbox("종류", ["전체"] + list(MENUS))
budget = st.number_input("내 예산(원)", min_value=0, value=12000, step=500)

# 고른 종류에서 예산 안에 드는 메뉴만 모읍니다
candidates = [(k, name) for k, group in MENUS.items() if kind in ("전체", k)
              for name, (price, _) in group.items() if price <= budget]

picks = st.session_state.menu_picks
if st.button("🎲 메뉴 뽑기", type="primary"):
    if not candidates:
        st.warning("예산에 맞는 메뉴가 없어요. 예산을 올리거나 종류를 바꿔 보세요.")
    else:
        # 방금 나온 메뉴는 빼고 뽑습니다. 하나뿐이면 그대로 뽑습니다
        fresh = [c for c in candidates if not picks or c != picks[-1]] or candidates
        picks.append(random.choice(fresh))

if picks:
    picked_kind, name = picks[-1]
    price, file_name = MENUS[picked_kind][name]
    picture = IMAGES / f"{file_name}.png"
    image_col, text_col = st.columns([1, 1], vertical_alignment="center")
    if picture.exists():  # 그림이 없어도 오류가 나지 않게 확인합니다
        image_col.image(str(picture))
    with text_col:
        st.caption(f"오늘의 {picked_kind}")
        st.header(f"오늘은 {name}!")
        st.write(f"예상 가격: {price:,}원")
        st.link_button("🗺️ 네이버 지도에서 찾기", "https://map.naver.com/p/search/" + quote(name))
    st.caption("지금까지: " + " → ".join(n for _, n in picks[-5:]))
