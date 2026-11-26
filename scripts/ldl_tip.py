#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ldl_tip.py — 종국이(GYM종국)의 '저녁 먹기 전 LDL 한마디' (2026-11-26 신설, 사용자 요청)

무엇을 하나:
  매일 17:00 쯤(cron) #pt-teacher 에 LDL 콜레스테롤 관리 팁을 **딱 한마디** 보낸다.
  독촉이 아니라 충고 — 기록이 있든 없든 상관없이 하루 한 번, 묻지도 혼내지도 않는다.
  내용은 Codex 조사 보고서(workspace/health/ldl_report_codex.md, 학회 지침·메타분석 출처)에서
  뽑은 문장을 날짜마다 돌려 쓴다(규칙 기반, AI 미사용 → 지어내기 없음).

개인 수치(.env, git 에 안 올라감 — 없으면 수치 없이 팁만 보냄):
  LDL_VALUE=163            최근 LDL (mg/dL)
  LDL_DATE=2026-10-23      검사한 날 → 재검 시기(4~12주 뒤) 안내에 씀
  LDL_TIP=off              끄기

사용:
  python3 ldl_tip.py              오늘 한마디 보내기(같은 날 두 번 안 보냄)
  python3 ldl_tip.py --dry-run    보내지 않고 내용만 출력
  python3 ldl_tip.py --now 2026-12-01T17:00   날짜 지정(검사용)
  python3 ldl_tip.py --force      오늘 이미 보냈어도 다시
표준 라이브러리만 → 시스템 python3 OK. 발송·DB 는 pt_briefing.py 것을 같이 쓴다.
"""
import os
import sys
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pt_briefing as pb

KST = ZoneInfo("Asia/Seoul")

# 한 줄씩 — 저녁 먹기 직전에 바로 써먹을 수 있는 것 위주. (출처: workspace/health/ldl_report_codex.md)
TIPS = [
    "저녁 고기 먹을 거면 삼겹살·갈비 말고 살코기나 생선으로 골라 ㅎ LDL 은 포화지방이 제일 크게 올린다.",
    "오늘 저녁 밥은 흰쌀 일부를 보리나 귀리로 바꿔 봐. 베타글루칸(수용성 섬유)이 LDL 을 잡아 준다 ㅎ",
    "회식이면 삼겹살만 시키지 말고 해산물·살코기 하나 같이 시켜. 쌈채소 듬뿍 ㅎ 술 양은 먼저 정하고 들어가.",
    "버터·크림·치즈 들어간 메뉴는 오늘 패스 ㅎ 크림파스타 대신 생선구이 정식이면 딱이야.",
    "단백질은 계속 챙겨. 근데 닭가슴살·두부·생선으로 ㅎ 가공육(햄·소시지·베이컨)은 포화지방 덩어리야.",
    "반찬에 콩·두부 하나 추가 ㅎ 콩은 단백질이랑 수용성 섬유를 같이 주는 LDL 관리 최고 재료다.",
    "계란은 먹어도 돼 ㅎ 대신 버터에 굽지 말고 삶아서. 노른자 여러 개 먹는 날은 일부를 흰자로.",
    "간식 땡기면 과자 말고 무염 견과류 한 줌 ㅎ 호두 같은 견과류가 LDL 을 조금 내려 준다는 연구가 있어.",
    "기름은 올리브유·카놀라유로 ㅎ 돼지기름·버터·팜유·코코넛유는 LDL 올리는 쪽이야.",
    "고등어·연어 같은 생선을 붉은 고기 대신 먹는 날을 늘려 ㅎ 일주일에 두 번이면 충분해.",
    "편의점이면 크림빵·소시지 대신 두유(무가당)·두부·과일·견과류 조합 ㅎ 닭가슴살은 나트륨 표시 확인하고.",
    "튀김은 오늘 쉬자 ㅎ 돈가스·치킨 튀김옷 기름이 LDL 엔 제일 손해다. 구이·찜으로.",
    "국물은 기름 둥둥 뜬 고기 육수보다 맑은 국으로 ㅎ 사골·곱창전골은 가끔만.",
    "채소부터 먹고 시작해 ㅎ 섬유가 먼저 들어가면 과식도 줄고 LDL 관리에도 좋다.",
    "포화지방 하루 13g 이하가 목표야(미국심장협회 기준, 2,000kcal) ㅎ 삼겹살 1인분이면 그거 거의 다 쓴다.",
    "오메가3 영양제로 LDL 잡겠다는 생각은 접어 ㅎ 그건 중성지방용이야. LDL 은 식단이 먼저.",
    "홍국 같은 '콜레스테롤 영양제' 혼자 사 먹지 마 ㅎ 약 성분이랑 같아서 부작용·오염 문제 있다. 의사랑 상의.",
    "차전자피 먹을 거면 물 한 컵 꼭 같이 ㅎ 처음엔 조금씩. 약 먹는 시간이랑은 떨어뜨려.",
    "운동은 지금처럼 계속 ㅎ 근데 운동만으론 LDL 이 크게 안 빠져. 오늘 저녁 메뉴가 더 중요하다.",
    "술은 줄이는 게 답이야 ㅎ 특히 안주가 문제지. 마시는 날은 튀김·삼겹살 안주부터 빼.",
    "체중 1kg 빠질 때 LDL 이 평균 1~2 정도 내려가 ㅎ 크진 않지만 쌓이면 다르다. 야식만 끊어도 시작이야.",
    "디저트는 과일로 ㅎ 케이크·아이스크림은 버터·크림 범벅이야.",
    "고기 먹을 땐 껍질·비계 떼고 ㅎ 그거 하나로 포화지방이 확 준다.",
    "라면 먹을 거면 스프 반, 계란 하나, 채소 듬뿍 ㅎ 팜유 튀긴 면은 자주는 안 된다.",
    "아침 귀리·저녁 보리밥 — 하루 두 번 섬유 넣으면 그게 약이야 ㅎ 수용성 섬유 5g 늘리면 LDL 평균 5 내려간다.",
    "우유·요거트는 저지방으로 ㅎ 치즈는 조금만. 유제품 지방도 포화지방이다.",
    "외식 메뉴 고를 때 기준 하나만 ㅎ '기름진 고기·크림·튀김' 셋 중 하나라도 들었으면 다른 거.",
    "주말에 몰아서 무너지면 평일 노력이 날아가 ㅎ 오늘 저녁도 그냥 평소처럼 깔끔하게.",
]


def status_line(today):
    """수치·재검 안내 한 줄(.env 에 값이 있을 때만). 매주 월요일 + 재검 시기 들어선 첫날에만 붙인다."""
    v = (os.getenv("LDL_VALUE") or "").strip()
    d = (os.getenv("LDL_DATE") or "").strip()
    if not v:
        return None
    try:
        tested = date.fromisoformat(d) if d else None
    except ValueError:
        tested = None
    parts = [f"📊 지난 LDL {v}" + (f" ({tested.month}/{tested.day})" if tested else "")
             + " — 위험인자가 1개 이하면 목표는 160 미만(한국지질·동맥경화학회). 거의 다 왔다 ㅎ"]
    if tested:
        lo, hi = tested + timedelta(weeks=4), tested + timedelta(weeks=12)
        if today < lo:
            parts.append(f"재검은 {lo.month}/{lo.day}~{hi.month}/{hi.day} 사이에.")
        elif today <= hi:
            parts.append(f"지금이 재검 시기야({hi.month}/{hi.day}까지) ㅎ 검사 예약 잡아. "
                         "혈압·HDL·흡연 여부도 같이 보고 목표 확정하자.")
        else:
            parts.append("재검 시기 지났다 ㅎ 결과 나오면 숫자 알려 줘.")
    return " ".join(parts)


def build(today):
    tip = TIPS[today.toordinal() % len(TIPS)]   # 날마다 다음 문장, 한 바퀴 돌 때까지 안 겹침
    text = f"🥗 저녁 먹기 전 LDL 한마디\n{tip}"
    line = status_line(today)
    if line and today.weekday() == 0:            # 월요일에만 수치·재검 안내
        text += "\n" + line
    return text


def main():
    args = sys.argv[1:]
    dry, force = "--dry-run" in args, "--force" in args
    now = datetime.now(KST)
    if "--now" in args:
        now = datetime.fromisoformat(args[args.index("--now") + 1]).replace(tzinfo=KST)
    today = now.date()

    pb.load_env()
    if (os.getenv("LDL_TIP") or "").lower() in ("off", "0", "false", "no"):
        print("[Skip] LDL_TIP=off — 꺼짐")
        return

    text = build(today)
    print(f"[ldl_tip] 보낼 내용:\n{text}")
    if dry:
        print("(--dry-run: 보내지 않음)")
        return

    con = pb.get_db()
    con.execute("CREATE TABLE IF NOT EXISTS ldl_tips (date TEXT PRIMARY KEY, sent_at REAL, text TEXT)")
    con.commit()
    if force:
        con.execute("DELETE FROM ldl_tips WHERE date=?", (today.isoformat(),))
        con.commit()
    cur = con.execute("INSERT OR IGNORE INTO ldl_tips (date, sent_at, text) VALUES (?,?,?)",
                      (today.isoformat(), now.timestamp(), text))
    con.commit()
    if cur.rowcount != 1:
        print(f"[Skip] {today} 한마디는 이미 보냄")
        con.close()
        return
    if pb.post_slack(text):
        print("✅ 슬랙 전송 완료")
    else:
        con.execute("DELETE FROM ldl_tips WHERE date=?", (today.isoformat(),))   # 실패 → 다음 실행 때 다시
        con.commit()
    con.close()


if __name__ == "__main__":
    main()
