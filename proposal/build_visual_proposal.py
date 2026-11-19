"""Build the submission draft as SVG/PNG diagrams, Markdown and vector PDF.
Requires Python 3, rsvg-convert and pdfunite. Set PROPOSAL_FONT_DIR if needed.
"""
from pathlib import Path
import html, os, subprocess, textwrap

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/proposal-figures'
OUT.mkdir(exist_ok=True)
TMP=ROOT/'.cache/proposal'
TMP.mkdir(parents=True,exist_ok=True)
FONTDIR=os.environ.get('PROPOSAL_FONT_DIR','/system/fonts')
config=TMP/'fonts.conf'
config.write_text(f'<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig><dir>{html.escape(FONTDIR)}</dir><cachedir>{TMP}/fontcache</cachedir></fontconfig>')
ENV={**os.environ,'FONTCONFIG_FILE':str(config)}
W,H=1440,900
# Primary HEX values from SK hynix official CI:
# https://www.skhynix.com/company/UI-FR-CP0402/
# Orange is used for accents/fills; dark text preserves readability.
INK='#242424'; PRIMARY='#EA002C'; SECONDARY='#F47725'; MUTED='#626262'; PALE='#F6F4F3'
pages=[]

def page(title,subtitle,kind,data,note,summary):
    pages.append(dict(title=title,subtitle=subtitle,kind=kind,data=data,note=note,summary=summary))

from proposal_content import build_pages
pages = build_pages()

# SVG primitives. Fixed-width panels and short explicit lines avoid clipping.
def esc(t): return html.escape(str(t))
def rect(x,y,w,h,fill=PALE,stroke='none',r=18): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}"/>'
def text(x,y,t,size=24,color=INK,weight=400,anchor="start"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{esc(t)}</text>'
def lines(x,y,t,size=24,color=MUTED,gap=43): return ''.join(text(x,y+i*gap,z,size,color) for i,z in enumerate(t.split('\n')))
def box(x,y,w,h,title,body,accent=PRIMARY):
    return rect(x,y,w,h,'#FFFFFF','#E4DFDC')+rect(x,y,7,h,accent,r=3)+text(x+26,y+49,title,27,INK if accent==SECONDARY else accent,700)+lines(x+26,y+99,body,23,gap=43)
def arrow(x1,y1,x2,y2,color=PRIMARY):
    return f'<path d="M{x1} {y1} L{x2} {y2}" fill="none" stroke="{color}" stroke-width="3" marker-end="url(#arrow)"/>'
def strip(t,y=681): return rect(64,y,1312,95,PALE)+lines(88,y+38,t,22,INK,gap=31)
def wrapped(t,width=65):
    # approximate display-width wrapping for CJK and Latin
    out=[]; row=''; units=0
    for word in t.split(' '):
        u=sum(1 if ord(c)>255 else .53 for c in word)+.53
        if units+u>width and row: out.append(row);row='';units=0
        row+=(' ' if row else '')+word;units+=u
    if row:out.append(row)
    return '\n'.join(out)

def draw(p,i):
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="900" viewBox="0 0 1440 900"><defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto"><path d="M0,0 L0,6 L8,3 z" fill="{PRIMARY}"/></marker></defs><g font-family="Noto Sans CJK KR, Noto Sans CJK, sans-serif">',rect(0,0,W,H,'#FCFBFA',r=0),rect(0,0,14,H,PRIMARY,r=0),rect(0,650,14,250,SECONDARY,r=0),text(64,51,'BUSINESS KNOWLEDGE  /  SERVICE PLATFORM',17,PRIMARY,700),text(64,111,p['title'],42,INK,700),text(64,157,p['subtitle'],23,MUTED)]
    k=p['kind'];d=p['data']
    if k=='cover':
        s+=[text(70,245,'온톨로지 기반',51,INK,700),text(70,314,'업무지식 연결 및',51,INK,700),text(70,383,'지능형 업무 서비스',51,PRIMARY,700)]
        for n,(t,b) in enumerate([('7개월','최대 사업기간'),('4명','개발인력'),('28인월','총 투입 규모')]):
            s+=[box(70+n*255,463,230,155,t,b)]
        for n,(t,b) in enumerate([('기존 기반','G-HeSS · 정형 결과 · RAG'),('신규 연결','업무 기능 · 역할 · 화면 · 조건'),('현장 서비스','작업 안내 · 자체 기록 · 요약')]):
            s+=[box(905,221+n*142,465,116,t,b,SECONDARY)]
            if n<2:s+=[arrow(1137,339+n*142,1137,360+n*142)]
    elif k in ('flow','system','scope'):
        for n,(t,b) in enumerate(d):
            s+=[box(64+n*452,248,408,270,t,b,SECONDARY if n==2 else PRIMARY)]
            if n<2:s+=[arrow(477+n*452,378,510+n*452,378)]
        s+=[strip(wrapped(p['summary'],55),555)]
    elif k=='example':
        s+=[box(64,238,300,317,d[0][0],d[0][1]),box(1066,238,310,317,d[2][0],d[2][1],SECONDARY)]
        s+=[rect(390,220,650,365,'#FFFFFF','#E4DFDC'),rect(390,220,650,65,PRIMARY),text(414,262,d[1][0],26,'#FFFFFF',700)]
        for n,row in enumerate(d[1][1].split('\n')):
            s+=[rect(407,301+n*52,616,45,PALE if n%2==0 else '#FFFFFF',r=5),text(423,331+n*52,row,23,INK)]
        s+=[arrow(366,393,386,393),arrow(1042,393,1062,393),strip(wrapped(p['summary'],55),630)]
    elif k=='network':
        s+=[rect(64,211,1312,510,'#FFFFFF','#E4DFDC'),text(88,250,'승인된 내부망 경로  /  망 구간 간 방화벽·인증·API 허용',25,PRIMARY,700)]
        for x,w,t in [(88,324,'접속 단말'),(461,430,'서비스 서버'),(940,410,'기존 내부 시스템')]:
            s+=[rect(x,279,w,49,PALE,r=8),text(x+20,311,t,23,INK,700)]
        s+=[box(88,352,324,230,'PC · 모바일 웹','사내 SSO / 개인 계정\n승인 브라우저\n서버 저장·로그아웃')]
        s+=[box(461,352,430,230,'S1~S5 / A1 / Agent','권한·개정·입력 확인\n관계 조회·필수 확인·기록\n감사·비밀값 보호')]
        s+=[box(940,352,410,295,'허용된 서버 간 연결','G-HeSS / 정형 결과·RAG\n사내 승인 모델 엔드포인트\n기존 인증·역할 정보\n추가 업무시스템 연계 없음',SECONDARY)]
        s+=[arrow(416,455,456,455),arrow(895,455,935,455),text(89,682,'브라우저에서 DB·모델·업무 쓰기 API에 직접 접속하지 않음',22,INK)]
    elif k in ('field_home','field_work','field_request'):
        # Browser application shell with visible identity, navigation and action state.
        s+=[rect(64,209,1312,547,'#FFFFFF','#E4DFDC'),rect(64,209,1312,57,PRIMARY,r=0),text(87,246,'업무 지원',25,'#FFFFFF',700),text(280,245,'사내망  |  사용자 A  |  설비 점검 역할',20,'#FFFFFF'),text(1190,245,'로그아웃',20,'#FFFFFF')]
        s+=[rect(64,266,223,490,PALE,r=0)]
        nav=['내 업무','작업 수행','규격·통제 조회','개정 영향','작업 이력·요약']
        selected={'field_home':0,'field_work':1,'field_request':4}[k]
        for n,title in enumerate(nav):
            y=296+n*57
            if n==selected:s+=[rect(77,y-26,196,45,'#FFFFFF',r=6),rect(77,y-26,5,45,PRIMARY,r=2)]
            s+=[text(94,y+3,title,21,PRIMARY if n==selected else INK,700 if n==selected else 400)]
        s+=[text(87,681,'개인 계정 사용',17,MUTED),text(87,710,'작업 종료 후 로그아웃',17,MUTED)]
        if k=='field_home':
            s+=[text(314,307,'담당 업무',28,INK,700),text(1120,305,'대상 선택 ▼',20,MUTED)]
            s+=[box(314,331,492,155,'점검 결과 검토','절차 PROC-003 v2 · 담당 기능\n작업 시작  /  매뉴얼 보기'),box(832,331,516,155,'규격·통제 확인','승인 규격과 통제 근거 조회\n자산 조회  /  G-HeSS 원문',SECONDARY)]
            s+=[text(314,530,'저장된 작업',24,INK,700),rect(314,549,1034,111,PALE,r=8),text(337,586,'RUN-001  |  EQ-DEMO-01  |  단계 2 / 3',22,INK),text(337,625,'서버 저장 14:32  ·  나의 수행 기록',19,MUTED),rect(1158,576,166,53,PRIMARY,r=8),text(1241,611,'이어서 수행',20,'#FFFFFF',700,anchor='middle'),text(314,716,'사용 가능한 업무와 원문은 현재 역할·접근 범위에 따라 표시됩니다.',19,MUTED)]
        elif k=='field_work':
            s+=[text(314,306,'EQ-DEMO-01  /  PROC-003 v2  /  RUN-001',24,INK,700),rect(314,325,1034,48,'#FFF0E6',r=7),text(336,356,'필수 확인 2 / 3  ·  미확인 항목 1개  ·  완료 보류',21,INK,700)]
            s+=[rect(314,391,237,244,PALE,r=8),text(334,429,'작업 단계',22,INK,700),lines(334,474,'1  대상 확인 완료\n2  지정 항목 확인\n3  결과·메모 기록',20,gap=51)]
            s+=[rect(570,391,461,244,'#FFFFFF','#E4DFDC',r=8),text(591,429,'현재 단계의 확인 항목',22,INK,700),lines(591,474,'[완료] 작업 대상 일치 확인\n[완료] 지정 항목 확인 기록\n[필수] 대상 상태 확인  □',20,INK,gap=51)]
            s+=[rect(1050,391,298,244,PALE,r=8),text(1070,429,'근거·주의 항목',22,INK,700),lines(1070,474,'절차 v2 · 4절\n적용 규격 보기\n예방 체크 보기',20,gap=51)]
            s+=[text(314,687,'서버 저장 완료 14:32  |  사용자 A',20,MUTED),rect(930,658,180,58,PRIMARY,r=8),text(1020,696,'기록 저장',21,'#FFFFFF',700,anchor='middle'),rect(1128,658,220,58,'#E4DFDC',r=8),text(1238,696,'완료 처리 불가',21,MUTED,700,anchor='middle')]
        else:
            s+=[text(314,307,'내 작업 이력 · 결과 요약',28,INK,700),rect(314,328,1034,80,PALE,r=7),text(336,361,'RUN-001  ·  기록 완료  ·  필수 확인 3 / 3',23,INK,700),text(336,390,'기간: 최근 7일  |  대상: EQ-DEMO-01  |  상태: 완료',18,MUTED)]
            rows=[('적용 기준','PROC-003 v2 / 원문 근거 보기'),('수행 기록','사용자 A · 완료 14:38 · 기록 버전 1'),('결과 요약','3개 단계 확인 완료 / 입력 메모 1건'),('수정 이력','수정본 작성 시 기존 완료 기록 보존')]
            for n,(label,value) in enumerate(rows):
                y=429+n*49
                s+=[rect(314,y,1034,43,PALE if n%2==0 else '#FFFFFF',r=4),text(332,y+29,label,20,INK,700),text(566,y+29,value,20,INK)]
            s+=[text(314,689,'요약 수치·상태는 저장된 기록을 기준으로 표시',19,MUTED),rect(930,658,180,58,'#FFFFFF',PRIMARY,r=8),text(1020,695,'원기록 보기',21,PRIMARY,700,anchor='middle'),rect(1128,658,220,58,PRIMARY,r=8),text(1238,695,'수정본 작성',21,'#FFFFFF',700,anchor='middle')]
    elif k=='mobile':
        for x,title in [(85,'내 업무'),(505,'작업 기록')]:
            s+=[rect(x,205,350,558,'#242424',r=30),rect(x+12,222,326,523,'#FFFFFF',r=22),rect(x+12,253,326,58,PRIMARY,r=0),text(x+30,290,title,25,'#FFFFFF',700),text(x+30,243,'내부망 · 사용자 A',15,MUTED)]
        s+=[text(115,354,'정기 점검 준비',25,INK,700),lines(115,401,'PROC-003 v2\n적용 조건·준비물 확인\n예방 체크 보기',19,gap=38),rect(112,518,296,56,PRIMARY,r=8),text(260,554,'작업 시작',21,'#FFFFFF',700,anchor='middle'),lines(115,619,'저장된 작업 RUN-001\n단계 2 / 3 · 이어서 작성',19,gap=36)]
        s+=[text(535,353,'EQ-DEMO-01',23,INK,700),lines(535,400,'단계 2 / 3\n대상 상태를 확인했습니까?\n● 예   ○ 아니오\n메모: 지정 항목 확인',19,INK,gap=43),rect(532,598,296,56,PRIMARY,r=8),text(680,634,'서버에 저장',21,'#FFFFFF',700,anchor='middle'),text(535,696,'저장 완료 14:32',18,MUTED)]
        s+=[box(913,231,463,220,'모바일 → PC 이어서 작성','같은 계정·같은 기록 조회\n서버 저장된 버전 재개\n동시 수정은 충돌 안내',SECONDARY),box(913,480,463,245,'현장 사용 조건','승인된 내부망·단말 사용\n온라인 상태에서 저장\n기기 반입 불가 시 PC 이용\n앱 설치·오프라인 기능 제외')]
    elif k=='field_constraints':
        widths=[300,535,477];xs=[64,364,899]
        s+=[rect(64,225,1312,57,PRIMARY,r=0)]
        for x,title in zip(xs,['현장 조건','서비스 반응','이용·운영 기준']):s+=[text(x+18,262,title,23,'#FFFFFF',700)]
        for n,row in enumerate(d):
            y=282+n*81
            s+=[rect(64,y,1312,80,'#FFFFFF' if n%2==0 else PALE,r=0)]
            for j,(x,value) in enumerate(zip(xs,row)):s+=[text(x+18,y+49,value,21,INK,700 if j==0 else 400)]
        s+=[rect(64,705,1312,63,PALE),text(88,745,'설계 가정은 M1에 사내 정책과 대조하고 실제 단말에서 시범 검증한다.',22,INK)]
    elif k=='portfolio':
        for n,(t,b) in enumerate(d[:4]):s+=[box(64+n*333,231,313,187,t,b)]
        s+=[rect(64,457,1312,77,PRIMARY),text(385,506,'공통 온톨로지 · 검수 · 배포 · 지식 API',29,'#FFFFFF',700)]
        for n,(t,b) in enumerate(d[4:]):s+=[box(64+n*448,579,416,130,t,b,SECONDARY),arrow(272+n*448,536,272+n*448,576)]
        for n in range(4):s+=[arrow(220+n*333,421,220+n*333,453)]
    elif k=='pipeline':
        for n,(t,b) in enumerate(d):
            row=n//3;col=n%3
            s+=[box(64+col*452,224+row*246,408,182,t,b,SECONDARY if row else PRIMARY)]
            if col<2:s+=[arrow(477+col*452,315+row*246,510+col*452,315+row*246)]
        s+=[f'<path d="M1190 409 L1190 440 L268 440 L268 465" fill="none" stroke="{PRIMARY}" stroke-width="3" marker-end="url(#arrow)"/>']
    elif k=='ontology':
        for n,(t,b) in enumerate([('구성원·유효 역할','기존 인증·역할 재사용'),('업무 기능','프로세스·담당·입출력'),('단위 작업','순서·조건·방법'),('화면·매뉴얼','업무 진입·수행 안내')]):
            s+=[box(64+n*333,236,313,150,t,b),]
            if n<3:s+=[arrow(381+n*333,311,394+n*333,311)]
        for n,(t,b) in enumerate([('규격','값·단위·시험 조건'),('통제·예방','의무·위험·필수 체크'),('수행 기록','사용 버전·입력·결과')]):
            s+=[box(175+n*390,490,360,150,t,b,SECONDARY)]
        s+=[arrow(886,390,886,438),f'<path d="M355 485 L355 440 L1135 440 L1135 485 M745 440 L745 485" stroke="{PRIMARY}" stroke-width="3" fill="none"/>',strip('모든 지식 관계 → 근거 조항·문서 개정·검수 이력으로 역추적',681)]
    elif k=='scenario':
        for n,(t,b) in enumerate(d):
            s+=[box(64+n*333,225,313,190,f'{n+1:02d} {t}',b)]
            if n<3:s+=[arrow(379+n*333,318,394+n*333,318)]
        s+=[rect(64,462,1312,270,'#FFFFFF','#E4DFDC'),text(90,506,'화면 구성 예시  |  설비 점검 / WORK-002',26,PRIMARY,700)]
        for n,(t,b) in enumerate([('왼쪽: 담당 업무','프로세스·기능 목록\n현재 단계·진행 상태'),('가운데: 작업 안내','방법·규격·예방 체크\n결과 입력·필수 증빙'),('오른쪽: 근거·동작','문서·개정·관련 매뉴얼\n확인 필요 / 요청 미리보기')]):s+=[box(88+n*429,531,405,166,t,b,SECONDARY)]
    elif k=='architecture':
        for n,(t,b) in enumerate([('G-HeSS / 기존','표준 문서·개정·관리 상태'),('정형 결과·RAG / 기존','가공 필드·청크·검색 근거'),('권한 원천 / 기존','사용자·역할·접근 범위')]):
            s+=[box(64+n*452,209,408,139,t,b)]
            s+=[arrow(268+n*452,352,268+n*452,395)]
        s+=[rect(64,400,1312,90,PRIMARY),text(170,439,'신규 서비스 기반: 원천 ID 매핑 → 업무 관계·조건 보강 → 지식 API',28,'#FFFFFF',700),text(369,475,'문서 원천 관리와 서비스 적용 버전의 책임 분리',22,'#FFFFFF')]
        for n,(t,b) in enumerate([('S1~S5 / A1 서비스','업무 안내·조회·관계 검수'),('서비스 내 조건 확인','권한·필수 항목·버전 확인'),('자체 서비스 저장소','체크리스트·이력·요약')]):
            s+=[box(64+n*452,552,408,153,t,b,SECONDARY)]
            if n<2:s+=[arrow(477+n*452,629,510+n*452,629)]
        s+=[arrow(268,494,268,547),arrow(720,494,720,547)]
    elif k=='timeline':
        # Header, bars, grid and milestones share one column definition.
        label_x=64
        grid_x=350
        grid_w=985
        col_w=grid_w/7
        grid_top=270
        row_h=65
        grid_bottom=grid_top+len(d)*row_h
        centers=[grid_x+(m+.5)*col_w for m in range(7)]
        s+=[rect(label_x,207,grid_x-label_x-16,49,PALE,r=8),text(label_x+18,239,'주요 수행 과제',22,INK,700)]
        for m,cx in enumerate(centers):
            s+=[rect(grid_x+m*col_w+5,207,col_w-10,49,PALE,r=8),text(cx,240,f'{m+1}개월차',23,PRIMARY,700,anchor='middle')]
        for n,(t,a,b) in enumerate(d):
            assert 1<=a<=b<=7
            y=grid_top+n*row_h
            s+=[rect(label_x,y,grid_x+grid_w-label_x,row_h-1,'#FFFFFF' if n%2==0 else '#F7F5F3',r=0),text(label_x+18,y+39,t,22,INK,700)]
            bx=grid_x+(a-1)*col_w+10
            bw=(b-a+1)*col_w-20
            s+=[rect(bx,y+17,bw,31,PRIMARY if n<3 else SECONDARY,r=7)]
        for m in range(8):
            x=grid_x+m*col_w
            s+=[f'<line x1="{x}" y1="{grid_top}" x2="{x}" y2="772" stroke="#E3DEDA" stroke-width="1"/>']
        s+=[text(label_x+18,706,'월별 완료 결과',22,INK,700)]
        milestones=[('범위·연계 확정','대상·API'),('관계·검수 기반','모델·A1'),('승인 자산 조회','S1·S3'),('작업·개정 조회','S2·S4'),('이력·모바일','S5·모바일'),('통합 시범·시험','품질·권한'),('검수·운영 전환','교육·인수')]
        for m,(heading,detail) in enumerate(milestones):
            cx=centers[m]
            s+=[rect(grid_x+m*col_w+8,678,col_w-16,82,PALE,r=8),text(cx,709,heading,17,PRIMARY if m<3 else INK,700,anchor='middle'),text(cx,739,detail,16,MUTED,anchor='middle')]
        s+=[f'<line x1="{label_x}" y1="{grid_bottom+4}" x2="{grid_x+grid_w}" y2="{grid_bottom+4}" stroke="#E3DEDA"/>']
    elif k=='staff':
        for n,(t,b) in enumerate(d):s+=[box(64+(n%2)*674,220+(n//2)*205,638,178,t,b)]
        s+=[strip('공수: 설계 3 + 원천 연계·관계 4 + API·기록·Agent 4 + PC 화면 5\n          + 모바일 웹 3 + 시험·전환 6 + 결함 보정 3 = 28인월',660)]
    # Footnotes and page furniture use the same margins on every page.
    s+=[f'<line x1="64" y1="853" x2="1376" y2="853" stroke="#E5DFDB" stroke-width="1"/>']
    s+=[lines(64,811,wrapped(p['note'],65),19,MUTED,gap=27),text(64,878,'제출 초안  |  2026.11.06',16,MUTED),text(1285,878,f'{i:02d} / {len(pages):02d}',16,PRIMARY,700),'</g></svg>']
    return ''.join(s)

md=['# 온톨로지 기반 현장 업무지식 서비스 구축 제안서','',
    '제출 초안 · 2026-11-06 · 최대 7개월 · 개발자 4명 · 28인월','',
    '[PDF 제안서](온톨로지_업무지식_플랫폼_제안서_제출초안.pdf) · [별첨 상세 설계](온톨로지_기반_업무지식_활용플랫폼_제안서.md)','']
pdfs=[]
for asset in OUT.iterdir():
    if asset.suffix in (".svg", ".png") and asset.stem.isdigit() and int(asset.stem)>len(pages):
        asset.unlink()
for i,p in enumerate(pages,1):
    stem=f'{i:02d}';svg=OUT/f'{stem}.svg';png=OUT/f'{stem}.png';pdf=TMP/f'{stem}.pdf'
    svg.write_text(draw(p,i))
    subprocess.run(['rsvg-convert','-o',str(png),str(svg)],env=ENV,check=True)
    subprocess.run(['rsvg-convert','-f','pdf','-o',str(pdf),str(svg)],env=ENV,check=True)
    pdfs.append(str(pdf))
    md.extend([f'## {i:02d}. {p["title"]}','',p['summary'],'',f'![{p["title"]}](proposal-figures/{stem}.png)','',p['note'],''])
    if p['kind']=='field_constraints':
        md.extend(['| 현장 조건 | 서비스 반응 | 이용·운영 기준 |','|---|---|---|'])
        md.extend('| '+' | '.join(row)+' |' for row in p['data'])
        md.append('')
    if p['kind']=='example':
        md.extend(['| 구분 | 제공 내용 |','|---|---|'])
        for label,body in p['data']:
            md.append('| '+label+' | '+body.replace('\n',' / ').replace('|','：')+' |')
        md.append('')
(ROOT/'docs/온톨로지_업무지식_플랫폼_제안서_제출초안.md').write_text('\n'.join(md))
subprocess.run(['pdfunite',*pdfs,str(ROOT/'docs/온톨로지_업무지식_플랫폼_제안서_제출초안.pdf')],check=True)
print(f'Built {len(pages)} pages: SVG, PNG, Markdown, PDF')
