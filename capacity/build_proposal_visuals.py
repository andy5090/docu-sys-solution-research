"""Draw proposal diagrams with the existing Pillow runtime; no service dependencies."""
from __future__ import annotations

import argparse
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/assets/ontology-proposal"
FONT = Path("/Users/andy/Library/Fonts/NotoSansKR-VF.otf")
NAVY, TEAL, AMBER = "#24485D", "#087C80", "#9B651F"
PALE, AQUA, SAND = "#EDF3F7", "#EAF6F4", "#FCF3E5"
INK, MUTED, LINE = "#17252D", "#536873", "#BDCDD5"


class Diagram:
    def __init__(self, height):
        self.image = Image.new("RGB", (1600, height), "white")
        self.draw = ImageDraw.Draw(self.image)

    def text(self, x, y, text, size=36, color=INK, bold=False, center=False):
        font = ImageFont.truetype(str(FONT), size)
        font.set_variation_by_axes([700 if bold else 400])
        for i, line in enumerate(text.split("\n")):
            width = self.draw.textlength(line, font=font)
            self.draw.text((x - width / 2 if center else x, y + i * size * 1.42),
                           line, font=font, fill=color, anchor="lt")

    def node(self, x, y, w, h, title, detail="", fill=PALE, edge=NAVY):
        self.draw.rounded_rectangle((x, y, x+w, y+h), radius=16,
                                    fill=fill, outline=edge, width=3)
        self.text(x+w/2, y+22, title, 40, bold=True, center=True)
        if detail:
            self.text(x+w/2, y+82, detail, 32, MUTED, center=True)

    def arrow(self, points, color=NAVY, dashed=False):
        for a, b in zip(points, points[1:]):
            if dashed:
                distance = math.dist(a, b)
                for start in range(0, int(distance), 22):
                    end = min(start+12, distance)
                    p = tuple(a[j]+(b[j]-a[j])*start/distance for j in (0,1))
                    q = tuple(a[j]+(b[j]-a[j])*end/distance for j in (0,1))
                    self.draw.line((p,q), fill=color, width=4)
            else:
                self.draw.line((a,b), fill=color, width=4)
        a,b=points[-2:]
        angle=math.atan2(b[1]-a[1], b[0]-a[0])
        ends=[(b[0]-18*math.cos(angle+v), b[1]-18*math.sin(angle+v)) for v in (-.45,.45)]
        self.draw.polygon([b,*ends], fill=color)

    def save(self, name):
        OUT.mkdir(parents=True, exist_ok=True)
        self.image.save(OUT/f"{name}.png", dpi=(250,250), optimize=True)


def overview():
    d=Diagram(640)
    for x,label in [(210,"원천 정보"),(800,"업무지식"),(1390,"현업 활용")]:
        d.text(x,15,label,36,bold=True,center=True)
    d.node(20,95,380,150,"문서와 개정","절차 · 기준 · 시행일")
    d.node(20,305,380,150,"현장 수정 요청","누락 · 예외 · 담당 오류")
    d.node(540,95,520,360,"승인된 업무지식","적용 조건과 근거 연결\n\n변경안 검토 → 책임자 승인\n\n버전과 이력 관리",AQUA,TEAL)
    d.node(1200,95,380,150,"업무 가이드","담당 · 순서 · 증빙")
    d.node(1200,305,380,150,"체크리스트와 AI","확인 항목 · 요청 초안")
    for y in (170,380):
        d.arrow([(400,y),(540,y)])
        d.arrow([(1060,y),(1200,y)])
    d.arrow([(1390,455),(1390,545),(210,545),(210,455)],TEAL)
    d.text(800,570,"사용 중 발견한 오류를 다음 검토로 연결",34,TEAL,center=True)
    d.save("01-overview")


def knowledge():
    d=Diagram(700)
    d.node(565,265,470,155,"단위 작업","업무 조건에 맞는 절차",AQUA,TEAL)
    for x,y,t,detail in [(20,65,"담당 역할","수행자 · 검토자"),(1200,65,"적용 조건","사업장 · 대상 · 시점"),
                         (20,465,"규격과 통제","값 · 단위 · 예방 항목"),(1200,465,"필요 증빙","양식 · 완료 조건")]:
        d.node(x,y,380,155,t,detail)
    d.node(565,35,470,145,"원문 근거","문서 개정 · 조항 · 표")
    d.node(565,510,470,145,"업무 사례","정상 · 예외 · 판단 보류",SAND,AMBER)
    d.arrow([(400,142),(485,142),(485,305),(565,305)])
    d.arrow([(1200,142),(1115,142),(1115,305),(1035,305)])
    d.arrow([(400,542),(485,542),(485,380),(565,380)])
    d.arrow([(1200,542),(1115,542),(1115,380),(1035,380)])
    d.arrow([(800,180),(800,265)])
    d.arrow([(800,420),(800,510)],AMBER)
    d.text(820,450,"적용 결과 확인",30,AMBER)
    d.save("02-knowledge")


def journey():
    d=Diagram(840)
    titles=[("1  업무 선택","대상과 조건 입력"),("2  기준 확인","절차와 근거 조회"),("3  수행 확인","체크와 증빙 입력"),("4  요청 승인","허용된 시스템 등록")]
    for i,(t,sub) in enumerate(titles):
        x=20+i*410
        d.node(x,20,330,150,t,sub,AQUA if i==3 else PALE,TEAL if i==3 else NAVY)
        if i<3:d.arrow([(x+330,95),(x+410,95)])
    d.draw.rounded_rectangle((20,240,1580,805),radius=12,outline=LINE,width=3,fill="white")
    d.text(55,270,"업무 가이드",42,bold=True)
    d.text(1225,280,"화면 구성 예시",32,MUTED)
    d.draw.line((50,340,1550,340),fill=LINE,width=2)
    d.draw.line((480,365,480,765),fill=LINE,width=2)
    d.text(55,375,"적용 조건",36,bold=True)
    d.text(55,440,"사업장  A\n업무 대상  선택값\n기준 시점  요청일",33)
    d.text(55,645,"적용 근거",36,bold=True)
    d.text(55,705,"문서 개정과 조항 보기",32,TEAL)
    d.text(530,375,"다음 단계와 확인 항목",36,bold=True)
    for y,txt,checked in [(450,"담당 역할 확인",True),(515,"필수 증빙 첨부",False),(580,"예외 적용 여부 확인",False)]:
        d.draw.rectangle((535,y,565,y+30),outline=TEAL,width=3)
        if checked:d.draw.line([(540,y+15),(549,y+25),(562,y+5)],fill=TEAL,width=4)
        d.text(590,y-2,txt,34)
    d.text(530,675,"미입력 증빙을 확인한 뒤 요청을 승인합니다",32,AMBER)
    d.text(530,738,"적용 오류 신고  ·  담당 오류 / 누락 / 예외",31,TEAL)
    d.save("03-journey")


def lifecycle():
    d=Diagram(690)
    positions=[(20,50),(585,50),(1150,50),(1150,390),(585,390),(20,390)]
    data=[("1  변경 접수","문서 개정 · 현장 제보","문서 관리자 / 사용자"),
          ("2  변경안 작성","근거 연결 · 후보 추출","시스템 지원"),
          ("3  영향 비교","담당 · 조건 · 증빙 변화","시스템 + 업무 책임자"),
          ("4  현업 승인","적용 범위 · 예외 확인","업무 책임자"),
          ("5  시행일 반영","동일 승인본 서비스 적용","운영 담당자"),
          ("6  사용과 피드백","반영 확인 · 오류 접수","현업 사용자")]
    for (x,y),(t,desc,owner) in zip(positions,data):
        human=t.startswith('4')
        d.node(x,y,430,185,t,desc,SAND if human else PALE,AMBER if human else NAVY)
        d.text(x+215,y+140,owner,28,MUTED,center=True)
    for a,b in [([(450,142),(585,142)],NAVY), ([(1015,142),(1150,142)],NAVY),
                ([(1365,235),(1365,390)],AMBER), ([(1150,482),(1015,482)],TEAL),
                ([(585,482),(450,482)],TEAL), ([(235,390),(235,235)],TEAL)]:d.arrow(a,b)
    d.text(800,645,"반려는 수정 후 재검토  ·  긴급 변경은 영향 업무를 우선 보류",32,AMBER,center=True)
    d.save("04-lifecycle")


def architecture():
    d=Diagram(740)
    d.text(195,15,"사내 자원 재사용",36,bold=True,center=True)
    for y,t,sub in [(90,"문서와 검색","파싱 결과 · Milvus"),(300,"가용 업무 DB","승인 · 이력 · 관계"),(510,"사내 LLM","추출 후보 · 설명")]:
        d.node(20,y,350,155,t,sub)
    d.draw.rounded_rectangle((460,90,1110,665),radius=18,outline=TEAL,width=4,fill="white")
    d.text(785,125,"FastAPI 업무 모듈",44,bold=True,center=True)
    d.text(785,195,"기존 배포 환경에 추가",32,MUTED,center=True)
    for y,t,desc in [(270,"조회와 가이드","권한 · 적용 조건 확인"),(405,"검수와 승인","변경안 · 근거 · 버전"),(540,"변경 처리 작업","제한된 시간대와 동시성")]:
        d.node(495,y,580,110,t,"",AQUA,TEAL)
        d.text(785,y+68,desc,28,MUTED,center=True)
    for y in (167,377,587):d.arrow([(370,y),(460,y)])
    d.arrow([(460,377),(370,377)])
    for y,t,sub in [(90,"현재 사용자 화면","가이드 · 체크리스트"),(300,"현재 에이전트","승인 지식 조회"),(510,"허용된 연계 API","사용자 승인 후 요청")]:
        d.node(1210,y,370,155,t,sub)
        d.arrow([(1110,y+77),(1210,y+77)])
    d.text(800,705,"별도 그래프 DB와 큐 없이 시작  ·  가용 DB의 영속 저장 기능은 사전 확인",31,MUTED,center=True)
    d.save("05-architecture")


def choices():
    d=Diagram(610)
    d.node(500,20,600,130,"사내 사용 가능 자원 확인","서버 · 패키지 반입 · 운영 주체",AQUA,TEAL)
    branches=[(20,"기존 DB 활용","관계 테이블 + 제한된 조회",NAVY,PALE),
              (570,"Neo4j 활용","가용 서버 + Cypher",TEAL,AQUA),
              (1120,"RDF와 SPARQL","RDFLib 또는 Fuseki",AMBER,SAND)]
    for x,t,sub,c,fill in branches:
        d.arrow([(800,150),(800,205),(x+230,205),(x+230,265)],c)
        d.node(x,265,460,175,t,sub,fill,c)
    d.text(250,470,"기본안\n기존 저장·운영 체계 재사용",32,NAVY,center=True)
    d.text(800,470,"선택안\n서버와 운영 여건 확보 시",32,TEAL,center=True)
    d.text(1350,470,"대안\n반입·저장·성능 확인 후",32,AMBER,center=True)
    d.save("06-choices")


def sparql():
    d=Diagram(670)
    d.text(30,10,"별도 서버가 어려운 경우",38,bold=True)
    d.draw.rounded_rectangle((20,80,1580,360),radius=16,outline=TEAL,width=3,fill="white")
    d.text(55,105,"동일 앱 배포 환경",31,TEAL)
    d.node(60,175,350,140,"FastAPI 업무 API","권한 · 질의 템플릿")
    d.node(580,175,420,140,"RDFLib","읽기 전용 SPARQL",AQUA,TEAL)
    d.node(1170,175,370,140,"승인 RDF 데이터","선정 업무만 적재")
    d.arrow([(410,245),(580,245)])
    d.arrow([(1170,245),(1000,245)])
    d.text(800,390,"영속 저장 → 버전 발행 → 프로세스별 로드  ·  승인 원본은 별도 보관",31,MUTED,center=True)
    d.text(30,475,"별도 실행 자원이 허용되는 경우",38,bold=True)
    d.node(20,550,500,105,"FastAPI 업무 API")
    d.node(990,550,590,105,"Fuseki + 영속 저장")
    d.arrow([(520,600),(990,600)],AMBER)
    d.text(755,550,"HTTP / SPARQL",31,AMBER,center=True)
    d.save("07-sparql")


def main():
    global FONT
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--font',type=Path,default=FONT)
    args=parser.parse_args()
    FONT=args.font
    for build in (overview,knowledge,journey,lifecycle,architecture,choices,sparql):build()
    print(f"Saved 7 diagrams to {OUT}")


if __name__ == '__main__':
    main()
