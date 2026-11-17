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
    d.node(565,265,470,155,"품질 검토 요청","적용 절차 Q-01 / R4",AQUA,TEAL)
    for x,y,t,detail in [(20,65,"검토 역할","품질 담당 · 공정 담당"),(1200,65,"적용 조건","사업장 A · 공정변경"),
                         (20,465,"요청 조건","필수 자료 누락 시 보류"),(1200,465,"필수 증빙","검사성적서 · 변경검토서")]:
        d.node(x,y,380,155,t,detail)
    d.node(565,35,470,145,"절차서 Q-01","R4 개정 · 3.2 조항")
    d.node(565,510,470,145,"확인할 결과","자료 누락 → 요청 보류",SAND,AMBER)
    d.arrow([(400,142),(485,142),(485,305),(565,305)])
    d.arrow([(1200,142),(1115,142),(1115,305),(1035,305)])
    d.arrow([(400,542),(485,542),(485,380),(565,380)])
    d.arrow([(1200,542),(1115,542),(1115,380),(1035,380)])
    d.arrow([(800,180),(800,265)])
    d.arrow([(800,420),(800,510)],AMBER)
    d.text(820,450,"적용 결과 확인",30,AMBER)
    d.save("02-knowledge")


def journey():
    d=Diagram(790)
    screen_header(d,"내 업무 가이드")
    d.text(50,190,"품질 검토 요청",42,bold=True)
    for x,w,label in [(50,350,"사업장  A"),(430,430,"제품  P-100"),(890,650,"요청 유형  공정변경")]:
        d.draw.rounded_rectangle((x,250,x+w,310),radius=6,outline=LINE,width=2,fill="white")
        d.text(x+15,265,label,30)
        d.draw.polygon([(x+w-35,275),(x+w-15,275),(x+w-25,286)],fill=MUTED)
    d.draw.line((50,325,1550,325),fill=LINE,width=2)
    d.draw.line((480,350,480,715),fill=LINE,width=2)
    d.text(50,360,"적용 절차",34,bold=True)
    d.text(50,415,"Q-01 / R4\n근거  3.2 조항",33)
    d.text(50,510,"원문 보기",29,TEAL)
    d.text(50,550,"검토 역할",34,bold=True)
    d.text(50,605,"품질 담당 · 공정 담당\n담당자 매핑 확인",31)
    d.text(530,360,"필수 증빙",36,bold=True)
    for y,txt,checked in [(435,"검사성적서  첨부 완료",True),(510,"변경검토서  미첨부",False)]:
        d.draw.rectangle((535,y,565,y+30),outline=TEAL,width=3)
        if checked:d.draw.line([(540,y+15),(549,y+25),(562,y+5)],fill=TEAL,width=4)
        d.text(590,y-2,txt,34)
    button(d,1190,490,320,"파일 첨부")
    d.text(530,595,"변경검토서를 첨부하면 검토 요청이 가능합니다",31,AMBER)
    button(d,530,660,240,"초안 저장")
    button(d,800,660,280,"검토 요청",disabled=True)
    d.text(1110,685,"적용 오류 신고",32,TEAL)
    d.save("03-journey")


def screen_header(d, active):
    d.draw.rounded_rectangle((20,20,1580,d.image.height-20),radius=12,outline=LINE,width=3,fill="white")
    d.text(50,50,"G-HeSS / 업무지식",40,bold=True)
    d.text(1190,60,"가상 데이터 예시",30,MUTED)
    for x,name in [(50,"내 업무 가이드"),(520,"개정 영향 검토"),(1030,"지식 운영 관리")]:
        d.text(x,120,name,34,TEAL if active==name else MUTED,bold=active==name)
    d.draw.line((50,170,1550,170),fill=LINE,width=2)


def button(d,x,y,w,label,disabled=False):
    d.draw.rounded_rectangle((x,y,x+w,y+70),radius=10,fill="#EFF1F2" if disabled else AQUA,
                            outline=LINE if disabled else TEAL,width=2)
    d.text(x+w/2,y+18,label,30,MUTED if disabled else TEAL,center=True)


def change_review():
    d=Diagram(850)
    screen_header(d,"개정 영향 검토")
    d.text(50,205,"절차서 Q-01  R3 → R4",40,bold=True)
    d.text(1110,215,"상태  승인 대기",32,AMBER)
    d.text(50,280,"적용 범위  사업장 A / 공정변경 요청",34)
    for x,title in [(50,"변경 전 R3"),(830,"변경 후 R4")]:
        d.text(x,365,title,35,bold=True)
    d.draw.line((780,350,780,550),fill=LINE,width=2)
    d.text(50,430,"증빙  검사성적서\n검토  품질 담당",33)
    d.text(830,430,"증빙  검사성적서 + 변경검토서\n검토  품질 담당 + 공정 담당",33,TEAL)
    d.draw.line((50,550,1550,550),fill=LINE,width=2)
    d.text(50,585,"영향 결과",35,bold=True)
    d.text(330,585,"공정변경 체크리스트에 증빙·검토 역할 추가",32)
    d.text(330,640,"진행 중 요청은 계속·보류·전환 여부 확인",32,AMBER)
    button(d,50,735,240,"원문 비교")
    button(d,750,735,240,"수정 요청")
    button(d,1020,735,210,"보류")
    button(d,1260,735,270,"지식 승인")
    d.save("08-change-review")


def knowledge_operations():
    d=Diagram(920)
    screen_header(d,"지식 운영 관리")
    d.text(50,205,"문서와 처리 상태",38,bold=True)
    d.text(50,270,"조회 조건  업무 / 개정 / 상태 / 담당자",31,MUTED)
    cols=[50,320,600,960,1280]
    for x,t in zip(cols,["문서","개정","처리 상태","검수 역할","배포 상태"]):d.text(x,340,t,31,bold=True)
    d.draw.line((50,390,1550,390),fill=LINE,width=2)
    for x,t in zip(cols,["Q-01","R4","검수 대기","품질 담당","미배포"]):d.text(x,415,t,33,TEAL)
    for x,t in zip(cols,["Q-01","R3","승인 완료","품질 담당","사용 중"]):d.text(x,480,t,33)
    d.draw.line((50,540,1550,540),fill=LINE,width=2)
    d.text(50,580,"Q-01 / R4  추출 후보 상세",35,bold=True)
    d.text(50,640,"원문 3.2\n공정변경 시 변경검토서 첨부",31)
    d.arrow([(650,685),(810,685)])
    d.text(850,635,"적용 조건  요청 유형 = 공정변경\n필수 증빙  변경검토서",31)
    button(d,50,765,240,"원문 열기")
    button(d,320,765,240,"후보 수정")
    button(d,1030,765,470,"개정 영향 검토로 이동")
    d.text(50,865,"후보 → 검수 → 승인 → 시행일 배포 → 반영 확인",29,MUTED)
    d.save("09-knowledge-operations")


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
    d.text(800,705,"승인 지식과 변경 이력을 기준으로 조회·검수·배포 기능 연결",31,MUTED,center=True)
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
    for build in (overview,knowledge,journey,change_review,knowledge_operations,architecture,choices,sparql):build()
    print(f"Saved 8 proposal visuals to {OUT}")


if __name__ == '__main__':
    main()
