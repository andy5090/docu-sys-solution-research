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
    d=Diagram(700)
    for x,label in [(185,"기존 문서 관리"),(810,"핵심 제공 범위"),(1430,"서비스 확장")]:
        d.text(x,15,label,34,bold=True,center=True)
    d.node(20,145,330,145,"G-HeSS","표준 제정 · 개정")
    d.node(20,395,330,145,"현업 검수","추출 · 매핑 확인")
    d.draw.rounded_rectangle((440,80,1180,580),radius=18,outline=TEAL,width=4,fill="white")
    d.text(810,110,"온톨로지 구축 기반",44,bold=True,center=True)
    for y,t,sub in [(190,"공통 지식 자산","개념 · 관계 · 조건 · 근거"),(320,"구축과 지속 운영","추출 · 검수 · 지식 반영"),(450,"배포와 공통 조회","같은 식별자와 지식 버전 활용")]:
        d.node(480,y,660,115,t,"",AQUA,TEAL)
        d.text(810,y+72,sub,30,MUTED,center=True)
    for y,t in [(130,"전용 에이전트"),(300,"연계 분석"),(470,"능동적 점검")]:
        d.node(1280,y,300,105,t)
        d.arrow([(1180,330),(1230,330),(1230,y+52),(1280,y+52)])
    for y in (217,467):d.arrow([(350,y),(440,y)],TEAL)
    d.text(800,625,"온톨로지 기반 구축 + 고객 아이디어 수집 → 선정 사례 검증 → 서비스 확장",32,bold=True,center=True)
    d.save("01-overview")


def knowledge():
    d=Diagram(700)
    d.text(800,10,"용어의 정의와 문서의 참조를 근거와 함께 관리",38,bold=True,center=True)
    d.node(20,130,390,155,"용어 A","정의 · 별칭 · 용어 ID")
    d.node(590,130,420,155,"문서 01","R4 / 2절 용어 설명",AQUA,TEAL)
    d.node(1190,130,390,155,"문서 02","문서 01을 명시적 참조")
    d.arrow([(410,208),(590,208)])
    d.text(500,158,"정의된 곳",28,MUTED,center=True)
    d.arrow([(1190,208),(1010,208)])
    d.text(1100,158,"참조함",28,MUTED,center=True)
    for x,t,sub in [(20,"공통 식별자","용어 ID · 문서 ID"),(590,"관계의 근거","문서 개정 · 원문 위치"),(1190,"지식 반영 상태","검수 결과 · 배포 버전")]:
        d.node(x,420,390 if x!=590 else 420,145,t,sub)
    for x in (215,800,1385):d.arrow([(800,285),(800,355),(x,355),(x,420)],TEAL)
    d.text(800,635,"명시적 참조는 연결로 관리  ·  문장 유사성은 관련 후보로 구분",32,bold=True,center=True)
    d.save("02-knowledge")


def journey():
    d=Diagram(720)
    d.text(800,15,"고객의 현업 아이디어를 실제 서비스로 구체화",40,bold=True,center=True)
    steps=[(20,"1  아이디어 수집","어려운 판단\n현재 확인 방법"),
           (425,"2  데이터 확인","원천 · 권한 · 갱신\n연결 키와 의미"),
           (830,"3  시범 구체화","분석 질문 1종\n화면 · 평가 사례"),
           (1235,"4  고객 검증","유용성 · 근거 확인\n보완 · 확대 · 보류")]
    for x,t,sub in steps:d.node(x,120,345,200,t,sub,AQUA if x==830 else PALE,TEAL if x==830 else NAVY)
    for x in (365,770,1175):d.arrow([(x,220),(x+60,220)],TEAL)
    d.draw.line((20,390,1580,390),fill=LINE,width=2)
    d.text(40,425,"아이디어 기록 예시",35,bold=True)
    d.text(40,495,"판단 질문",31,TEAL,bold=True)
    d.text(320,495,"계획과 현황의 차이에서 무엇을 더 확인해야 하는가",31)
    d.text(40,555,"필요 정보",31,TEAL,bold=True)
    d.text(320,555,"대상 · 기간 · 계획 · 현황 · 연결할 업무 데이터",31)
    d.text(40,615,"기대 결과",31,TEAL,bold=True)
    d.text(320,615,"비교 결과 · 연결 근거 · 추가 확인 항목",31)
    d.text(800,680,"고객 피드백 → 개념과 관계 보완 + 분석 흐름과 화면 개선",30,bold=True,center=True)
    d.save("03-journey")


def screen_header(d, active, management=False):
    d.draw.rounded_rectangle((20,20,1580,d.image.height-20),radius=12,outline=LINE,width=3,fill="white")
    d.text(50,50,"G-HeSS / 온톨로지 관리" if management else "G-HeSS / 업무지식",40,bold=True)
    d.text(1190,60,"화면 구성 예시" if management else "서비스 화면 구상",30,MUTED)
    tabs=[(50,"개념과 관계"),(420,"원문과 근거"),(800,"지식 변경 검수"),(1190,"지식 배포 이력")] if management else [(50,"분석 에이전트"),(420,"연결 근거"),(800,"점검 설정"),(1190,"분석 이력")]
    for x,name in tabs:
        d.text(x,120,name,32,TEAL if active==name else MUTED,bold=active==name)
    d.draw.line((50,170,1550,170),fill=LINE,width=2)


def button(d,x,y,w,label,disabled=False):
    d.draw.rounded_rectangle((x,y,x+w,y+70),radius=10,fill="#EFF1F2" if disabled else AQUA,
                            outline=LINE if disabled else TEAL,width=2)
    d.text(x+w/2,y+18,label,30,MUTED if disabled else TEAL,center=True)


def change_review():
    d=Diagram(850)
    screen_header(d,"지식 변경 검수",management=True)
    d.text(50,205,"문서 01  R3 → R4 / 원문 확정",40,bold=True)
    d.text(1080,215,"지식 상태  검수 대기",31,AMBER)
    d.text(50,280,"변경 위치  2절 용어 설명 / 용어 A",34)
    for x,title in [(50,"R3 기반 지식"),(830,"R4 추출 후보")]:d.text(x,365,title,35,bold=True)
    d.draw.line((780,350,780,550),fill=LINE,width=2)
    d.text(50,430,"정의 문구  기존 설명\n출처  문서 01 R3 / 2절",33)
    d.text(830,430,"정의 문구  변경된 설명\n출처  문서 01 R4 / 2절",33,TEAL)
    d.draw.line((50,550,1550,550),fill=LINE,width=2)
    d.text(50,585,"확인 대상",35,bold=True)
    d.text(330,585,"용어 A의 정의 · 출처 / 문서 02의 참조 연결",32)
    d.text(330,640,"원문 R4 → 추출·매핑 검수 → 지식 K-014 반영",32,AMBER)
    button(d,50,735,240,"원문 비교")
    button(d,750,735,240,"후보 수정")
    button(d,1020,735,210,"보류")
    button(d,1260,735,270,"반영 승인")
    d.save("08-change-review")


def knowledge_operations():
    d=Diagram(920)
    screen_header(d,"개념과 관계",management=True)
    d.text(50,205,"용어 A  정의와 연결 정보",38,bold=True)
    d.text(50,270,"유형  용어    정의 · 별칭 · 원문 근거를 함께 관리",31,MUTED)
    cols=[50,310,660,1020,1310]
    for x,t in zip(cols,["관계","대상","근거 위치","문서 개정","지식 상태"]):d.text(x,340,t,31,bold=True)
    d.draw.line((50,390,1550,390),fill=LINE,width=2)
    for x,t in zip(cols,["정의된 곳","문서 01","2절 용어 설명","R4","검수 대기"]):d.text(x,415,t,31,TEAL)
    for x,t in zip(cols,["정의된 곳","문서 01","2절 용어 설명","R3","반영 완료"]):d.text(x,480,t,31)
    d.draw.line((50,540,1550,540),fill=LINE,width=2)
    d.text(50,580,"정의와 출처의 변경 후보",35,bold=True)
    d.text(50,640,"확정 원문  문서 01 R4 / 2절\n변경된 용어 설명 확인",31)
    d.arrow([(650,685),(810,685)])
    d.text(850,635,"용어 A의 정의 갱신 후보\n출처를 R4로 연결",31)
    button(d,50,765,240,"근거 보기")
    button(d,320,765,240,"후보 수정")
    button(d,1030,765,470,"지식 변경 검수로 이동")
    d.text(50,855,"확정 원문 → 추출 후보 → 지식 검수 → 온톨로지 반영",29,MUTED)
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
    for y,t,sub in [(90,"G-HeSS 문서","확정본 · 개정 · 시행일"),(300,"기존 검색·저장","파싱 결과 · Milvus"),(510,"AI 처리 기능","개념 · 관계 변경 후보")]:
        d.node(20,y,350,155,t,sub)
    d.draw.rounded_rectangle((460,90,1110,665),radius=18,outline=TEAL,width=4,fill="white")
    d.text(785,125,"온톨로지 구축 기반",44,bold=True,center=True)
    d.text(785,195,"기존 배포 환경에 추가",32,MUTED,center=True)
    for y,t,desc in [(270,"지식 생성과 갱신","LLM Wiki · 개념과 관계"),(405,"지식 검수와 배포","추출 · 매핑 · 지식 버전"),(540,"공통 조회 인터페이스","권한 · 조건 · 근거 반환")]:
        d.node(495,y,580,110,t,"",AQUA,TEAL)
        d.text(785,y+68,desc,28,MUTED,center=True)
    for y in (167,377,587):d.arrow([(370,y),(460,y)])
    d.arrow([(460,377),(370,377)])
    for y,t,sub in [(90,"운영 관리 화면","개념 · 관계 · 지식 검수"),(300,"단계별 조회 구성","파일 기반 → 서버 확장"),(510,"활용 서비스","선정 사례부터 연결")]:
        d.node(1210,y,370,155,t,sub)
        d.arrow([(1110,y+77),(1210,y+77)])
    d.text(800,705,"G-HeSS는 표준 문서 제정·개정  ·  온톨로지 기반은 확정 문서의 지식 반영",31,MUTED,center=True)
    d.save("05-architecture")


def choices():
    d=Diagram(680)
    for x,label in [(250,"1  지식 축적"),(800,"2  구조화 조회"),(1350,"3  서버 운영")]:
        d.text(x,20,label,38,bold=True,center=True)
    d.node(20,170,460,210,"LLM Wiki","Markdown + 구조화 필드\n개념 · 관계 · 근거",AQUA,TEAL)
    d.node(570,170,460,210,"RDF 파일 + RDFLib","승인 버전 로드\nSPARQL 조회")
    d.node(1120,110,460,145,"Fuseki","RDF · SPARQL 유지",SAND,AMBER)
    d.node(1120,340,460,145,"Neo4j","속성 그래프 · Cypher",SAND,AMBER)
    d.arrow([(480,275),(570,275)],TEAL)
    d.arrow([(1030,235),(1070,235),(1070,182),(1120,182)],AMBER)
    d.arrow([(1030,315),(1070,315),(1070,412),(1120,412)],AMBER)
    d.text(1350,285,"요구와 자원에 따라 선택",28,AMBER,center=True)
    d.text(250,430,"선정 업무부터 구축",31,TEAL,center=True)
    d.text(800,430,"명시적인 조건·관계 조회",31,NAVY,center=True)
    d.draw.line((20,545,1580,545),fill=LINE,width=2)
    d.text(800,575,"공통으로 유지  개념 ID · 관계 의미 · 근거 · 지식 검수 · 배포 버전",31,bold=True,center=True)
    d.text(800,630,"LLM Wiki는 이후 단계에서도 지식 작성·갱신에 활용",31,MUTED,center=True)
    d.save("06-choices")


def sparql():
    d=Diagram(670)
    d.text(30,10,"2단계  파일 기반 RDF·SPARQL 조회",38,bold=True)
    d.draw.rounded_rectangle((20,80,1580,360),radius=16,outline=TEAL,width=3,fill="white")
    d.text(55,105,"동일 앱 배포 환경",31,TEAL)
    d.node(60,175,350,140,"업무지식 API","권한 · 질의 템플릿")
    d.node(580,175,420,140,"RDFLib","읽기 전용 SPARQL",AQUA,TEAL)
    d.node(1170,175,370,140,"승인 RDF 파일","Turtle · 배포 버전")
    d.arrow([(410,245),(580,245)])
    d.arrow([(1170,245),(1000,245)])
    d.text(800,390,"영속 저장 → 지식 버전 발행 → 프로세스별 로드  ·  지식 기록은 별도 보관",31,MUTED,center=True)
    d.text(30,475,"3단계  RDF·SPARQL을 유지하는 Fuseki 확장",38,bold=True)
    d.node(20,550,500,105,"업무지식 API")
    d.node(990,550,590,105,"Fuseki + 영속 저장")
    d.arrow([(520,600),(990,600)],AMBER)
    d.text(755,550,"HTTP / SPARQL",31,AMBER,center=True)
    d.save("07-sparql")


def wiki():
    d=Diagram(700)
    d.text(800,10,"확정 문서에서 개념과 관계를 축적하는 LLM Wiki 적용안",38,bold=True,center=True)
    d.node(20,115,360,150,"G-HeSS 원문","확정 개정 · 시행일")
    d.node(20,390,360,150,"관리 규칙","유형 · 병합 · 갱신 기준")
    d.draw.rounded_rectangle((510,115,1110,540),radius=16,outline=TEAL,width=3,fill=AQUA)
    d.text(810,140,"LLM Wiki 지식 항목",40,bold=True,center=True)
    d.text(550,215,"개념  용어 A / 고유 ID\n정의 · 별칭 · 개념 유형\n정의된 곳  문서 01 R4 / 2절\n참조 관계  문서 02 → 문서 01\n관계별 근거 · 검수 상태\n지식 배포 버전 · 변경 이력",31)
    d.node(1240,115,340,150,"지식 검수","추출 · 매핑 확인")
    d.node(1240,390,340,150,"조회 데이터","승인 관계와 조건")
    for y in (190,465):d.arrow([(380,y),(510,y)])
    d.arrow([(1110,190),(1240,190)],TEAL)
    d.arrow([(1410,265),(1410,390)],TEAL)
    d.text(800,590,"확정 문서 수신 → 영향 항목 갱신 → 지식 검수 → 조회 반영",32,bold=True,center=True)
    d.text(800,645,"지식 기록과 구조화 필드 보관 → 지식 버전 발행 → 조회 데이터 생성",30,MUTED,center=True)
    d.save("10-wiki")


def agent():
    d=Diagram(880)
    screen_header(d,"분석 에이전트")
    d.text(50,205,"계획과 현황을 비교하고 관련 업무에서 확인할 항목을 알려주세요",33,bold=True)
    for x,w,label in [(50,460,"분석 대상  고객과 선정"),(540,430,"기간  사용자가 지정"),(1000,530,"데이터 시점 · 버전 표시")]:
        d.draw.rounded_rectangle((x,280,x+w,345),radius=8,outline=LINE,width=2,fill=PALE)
        d.text(x+20,300,label,29)
    d.draw.line((760,385,760,685),fill=LINE,width=2)
    d.text(50,390,"비교 결과",35,bold=True)
    d.text(50,455,"계획 · 현황 · 차이\n대상과 기간 · 단위 일치 확인\n원천 값과 계산 근거 열람",32)
    d.text(830,390,"연결 분석과 다음 확인",35,bold=True)
    d.text(830,455,"관련 업무의 연결 경로\n확인된 사실 / 연관 가설 구분\n추가로 조회할 항목 제안",32,TEAL)
    d.text(50,635,"근거  원천 데이터 · 조회 시각 · 계획 버전 · 지식 배포 버전",30,MUTED)
    d.text(50,700,"능동적 점검  고객이 정한 관심 대상과 주기 · 조건으로 분석",31,AMBER)
    button(d,50,775,310,"연결 근거 보기")
    button(d,390,775,280,"추가 분석")
    button(d,1240,775,280,"판단 피드백")
    d.save("11-agent")


def neo4j_example():
    d=Diagram(680)
    d.text(800,10,"질문  문서 01의 정의가 바뀌면 무엇을 확인해야 하는가",36,bold=True,center=True)
    d.node(20,115,360,150,"용어 A","정의 · 별칭")
    d.node(600,115,400,150,"문서 01","R4 / 2절 용어 설명",AQUA,TEAL)
    d.node(1220,115,360,150,"문서 02","명시적 참조 근거")
    d.arrow([(380,190),(600,190)])
    d.text(490,140,"정의된 곳",28,MUTED,center=True)
    d.arrow([(1220,190),(1000,190)])
    d.text(1110,140,"참조함",28,MUTED,center=True)
    d.node(310,400,440,150,"확인할 지식","용어 정의 · 출처 갱신")
    d.node(890,400,440,150,"확인할 연결","참조 근거 · 개정 일치")
    d.arrow([(750,265),(750,330),(530,330),(530,400)],TEAL)
    d.arrow([(850,265),(850,330),(1110,330),(1110,400)],TEAL)
    d.text(800,610,"Cypher로 연결 경로 조회 → 확인 대상 표시 → 근거 검토",34,bold=True,center=True)
    d.save("12-neo4j")


def rdf_query():
    d=Diagram(670)
    d.text(800,15,"대상과 관계를 RDF 문장으로 표현",38,bold=True,center=True)
    for x,t in [(245,"주체"),(800,"관계"),(1350,"대상 또는 값")]:d.text(x,95,t,30,MUTED,center=True)
    for y,a,r,b in [(155,"용어 A","정의된 곳","문서 01 R4 / 2절"),(275,"문서 02","참조함","문서 01"),(395,"용어 A","표기","용어 A")]:
        for x,w,t in [(20,450,a),(1120,460,b)]:
            d.draw.rounded_rectangle((x,y,x+w,y+85),radius=10,fill=PALE,outline=LINE,width=2)
            d.text(x+w/2,y+24,t,32,center=True)
        d.arrow([(470,y+43),(1120,y+43)],TEAL)
        d.draw.rectangle((660,y,940,y+80),fill="white")
        d.text(800,y+20,r,32,TEAL,center=True)
    d.draw.line((20,535,1580,535),fill=LINE,width=2)
    d.text(30,565,"SPARQL 질문  문서 01을 참조하는 문서는 무엇인가",32,bold=True)
    d.text(30,620,"조회 결과  문서 02 + 참조 근거 · 개정 · 지식 배포 버전",32,TEAL)
    d.save("13-rdf-query")


def service_extensions():
    d=Diagram(660)
    for x,t,sub in [(20,"실시간 현황","값 · 시각 · 단위"),(570,"계획 데이터","대상 · 기간 · 계획 버전"),(1120,"관련 업무 데이터","연결 키 · 업무별 정보")]:
        d.node(x,25,460,130,t,sub)
        d.arrow([(x+230,155),(x+230,200),(800,200),(800,245)],TEAL)
    d.node(20,245,1560,130,"온톨로지와 데이터 연결 명세","공통 개념 · ID 대응 · 관계 의미 · 근거 · 조회 범위",AQUA,TEAL)
    d.arrow([(800,375),(800,430)],TEAL)
    d.node(20,430,1560,125,"분석 에이전트","대상 해석 → 조회 선택 → 계산과 연결 분석 → 후속 확인 제안")
    d.text(800,605,"비교 결과 · 연결 경로 · 근거 · 다음 확인  |  고객 아이디어로 구체화",32,bold=True,center=True)
    d.save("14-services")


def main():
    global FONT
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--font',type=Path,default=FONT)
    args=parser.parse_args()
    FONT=args.font
    for build in (overview,knowledge,journey,change_review,knowledge_operations,architecture,choices,sparql,wiki,agent,neo4j_example,rdf_query,service_extensions):build()
    print(f"Saved 13 proposal visuals to {OUT}")


if __name__ == '__main__':
    main()
