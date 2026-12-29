#!/usr/bin/env python3
"""Generate standalone bilingual policy HTML files. Python standard library only."""
from pathlib import Path
from html import escape
from string import Template
import argparse, json, re
from datetime import date

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "_privacy"
BASE = "https://smok95.github.io"
DATA = json.loads((SRC / "apps.json").read_text())
PAGE = Template((SRC / "page.html").read_text())
def e(v): return escape(v, quote=True)
def p(s): return f'<p>{e(s)}</p>'
def link(label,url):
    assert url.startswith(("https://","mailto:","/privacy/"))
    return f'<a href="{e(url)}">{e(label)}</a>'
def section(head,body): return f'<h2>{e(head)}</h2>{body}'
def content(app,lang):
    ko=lang=="ko"
    nav = p("적용 앱: "+app["name_ko"]+" ("+app["package"]+"). Google Play 개발자: chiwawa. 개인정보 보호책임자: 김종국." if ko else f'App: {app["name_en"]} ({app["package"]}). Google Play developer: chiwawa. Developer and privacy contact: Kim Jong Kuk.')
    blocks=[nav,section("처리하는 정보 및 목적" if ko else "Information and purposes",p(app["local_"+lang]))]
    if app["ads"]:
        a=("Google AdMob은 광고 제공·광고 효과 측정·오류 진단·부정 이용 방지를 위해 IP 주소(대략적인 위치 추정), 기기 및 광고 식별자, 앱 상호작용, 오류·성능 정보 등을 수집·처리할 수 있습니다. 광고 정보는 암호화 통신으로 처리되며 Google 정책과 법령에 따라 보유·삭제됩니다. 정보는 국외에서 처리될 수 있습니다." if ko else "Google AdMob may process IP addresses (including approximate location), device and advertising identifiers, app interactions, diagnostics and performance information for advertising, measurement, diagnostics and fraud prevention. Advertising information is transmitted using encryption and retained/deleted under Google's policies and applicable law. It may be processed outside Korea.")
        blocks.append(section("광고 및 외부 서비스" if ko else "Advertising and third-party services",p(a)+"<p>"+link("Google 데이터 처리 안내" if ko else "Google data processing information","https://policies.google.com/technologies/partner-sites?hl="+lang)+" · "+link("Google 개인정보처리방침" if ko else "Google privacy policy","https://policies.google.com/privacy?hl="+lang)+"</p>"))
    if app["analytics"]:
        blocks.append(section("선택적 이용 통계" if ko else "Optional usage analytics",p("통계 기능을 지원하는 버전에서는 이용자가 동의한 경우에만 Google Analytics(Firebase)를 통해 이용시간, 접속 국가·대략적인 위치, 앱 인스턴스 식별자, 기기·앱 정보와 게임 시작/종료, 격자 크기, 점수, 최고 타일, 플레이 시간, 2048 달성 여부를 게임 개선 목적으로 처리합니다. 이름, 이메일, 정확한 위치 및 게임판 전체는 전송하지 않으며 광고 개인화용 통계 사용은 설정하지 않습니다. 동의하지 않아도 게임을 이용할 수 있습니다. 설정 → 이용 통계(Usage analytics)에서 언제든 철회할 수 있습니다. 데이터는 Google에 암호화 통신으로 전송됩니다." if ko else "In versions supporting usage analytics, only with opt-in consent, Google Analytics (Firebase) processes usage and duration, country/approximate location, app-instance identifiers, device/app information and game starts/ends, grid size, score, highest tile, play time and reaching 2048 to improve the game. Names, email addresses, precise location and whole game boards are not sent for analytics; analytics-based ad personalization is disabled. Declining does not prevent play. Withdraw consent in Settings → Usage analytics. Data is transmitted securely to Google.")+p("서버의 이벤트 수준 데이터는 2개월, 사용자 수준 데이터는 마지막 활동부터 14개월 보관 후 월별 삭제 처리됩니다. 개인을 식별하지 않는 표준 집계 보고서는 이 보유기간 설정의 영향을 받지 않습니다. 철회하면 이후 수집을 중단하고 기기의 통계 데이터와 앱 인스턴스 식별자를 초기화하지만 기존 서버 데이터는 즉시 삭제되지 않습니다. 철회 또는 앱 삭제 전에 설정 → 이용 통계 → 삭제 요청 ID를 복사하여 개별 삭제를 요청할 수 있습니다. ID가 없으면 해당 데이터를 확인하기 어려울 수 있습니다." if ko else "Event-level data is retained on Analytics servers for 2 months; user-level data for 14 months from the last activity, followed by monthly deletion processing. Non-identifying standard aggregate reports are not affected by these settings. Withdrawal stops future collection and resets local analytics data and the app-instance identifier; previously transmitted data is not immediately erased. Copy the deletion request ID in Settings → Usage analytics before opting out or uninstalling to request deletion of identifiable app-instance data. Without the ID it may be difficult to identify the records.")+"<p>"+link("통계 데이터 삭제 요청" if ko else "Request analytics data deletion",BASE+"/2048-data-deletion.html")+" · "+link("Google 데이터 보관 안내" if ko else "Google retention information","https://support.google.com/analytics/answer/7667196?hl="+lang)+"</p>"))
    for item in app["sections"]:
        body=p(item[lang])
        if item["links"]: body+="<p>"+" · ".join(link(x[lang],x["url"]) for x in item["links"])+"</p>"
        blocks.append(section(item["title_"+lang],body))
    blocks.append(section("보유 및 삭제" if ko else "Retention and deletion",p("기기에 저장된 데이터는 앱 내 관리 기능 또는 기기의 앱 데이터 삭제·제거로 지울 수 있습니다. 기기 백업 설정에 따라 복원될 수 있습니다." if ko else "On-device data can be removed using available in-app controls, clearing app data or uninstalling. Device backups may restore data.")))
    if not app["ads"] and not app["account"] and not app["analytics"]: blocks.append(p("개발자 서버에 개인정보를 수집하거나 전송하지 않습니다." if ko else "Personal data is not collected or sent to a developer server."))
    rights=("개인정보 열람·정정·삭제·처리 정지와 동의 철회 등 권리 행사 및 문의는 아래 연락처로 요청할 수 있습니다." if ko else "Contact us below to request access, correction, deletion, restriction, withdrawal of consent or other privacy assistance.")
    if app["ads"]: rights+=(" Android 설정에서 광고 ID와 맞춤 광고를 관리할 수 있습니다. 개발자가 보유하지 않는 광고 정보는 Google의 개인정보 도구로 관리할 수 있습니다." if ko else " Manage advertising identifiers and personalization in Android settings. Advertising data not held by the developer can be managed using Google’s privacy tools.")
    blocks.append(section("이용자 권리 및 문의" if ko else "Rights and contact",p(rights)+f'<div class="contact">{e("개인정보 보호책임자: 김종국 (chiwawa)" if ko else "Privacy contact: Kim Jong Kuk (chiwawa)")}<br>{link(app["contact"],"mailto:"+app["contact"])}</div>'))
    if app["ads"]: blocks.append(section("아동의 개인정보" if ko else "Children’s privacy",p("만 13세 미만 아동을 대상으로 하지 않으며 고의로 아동의 개인정보를 수집하지 않습니다." if ko else "The app is not directed at children under 13, and does not knowingly collect their personal data.")))
    else: blocks.append(section("아동의 개인정보" if ko else "Children’s privacy",p("아동을 포함한 이용자의 개인정보를 서버로 수집하거나 공유하지 않습니다." if ko else "No personal information from users, including children, is collected on a server or shared.")))
    blocks.append(section("방침의 변경" if ko else "Policy updates",p("법령 또는 서비스 변경에 따라 개정할 수 있으며 변경 내용과 개정일을 이 페이지에 게시합니다." if ko else "If laws or the service change, the revised policy and update date will be posted on this page.")))
    return "\n".join(blocks)
def output():
    files={}
    assert len({a["slug"] for a in DATA})==len(DATA)
    assert len({a["package"] for a in DATA})==len(DATA)
    for a in DATA:
        slug=a["slug"]
        assert re.fullmatch(r"[a-z0-9-]+",slug)
        icon=f"/privacy/icons/{slug}.png"
        assert (ROOT/icon.lstrip("/")).is_file(),icon
        d=date.fromisoformat(a["revision"])
        path=f"privacy/{slug}/index.html"
        page=PAGE.substitute(date_ko=f"{d.year}년 {d.month}월 {d.day}일",date_en=f"{d.strftime('%B')} {d.day}, {d.year}",title=e(a["name_ko"]+" 개인정보처리방침 / "+a["name_en"]+" Privacy Policy"),description=e(a["name_ko"]+"의 개인정보처리방침. "+a["name_en"]+" privacy policy."),canonical=BASE+f"/privacy/{slug}/",icon=icon,name_ko=e(a["name_ko"]),name_en=e(a["name_en"]),package=e(a["package"]),ko_body=content(a,"ko"),en_body=content(a,"en"))
        for target in [path]+a["aliases"]:
            assert target not in files and not target.startswith("/") and ".." not in Path(target).parts
            files[target]=page
    rows=[]
    for a in DATA:
        if a["archived"]: continue
        rows.append(f'<li><a href="/privacy/{a["slug"]}/"><img src="/privacy/icons/{a["slug"]}.png" width="44" height="44" alt=""><span>{e(a["name_ko"])}<small lang="en">{e(a["name_en"])}</small></span></a></li>')
    files["privacy/index.html"]='<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>개인정보처리방침 | chiwawa</title><link rel="stylesheet" href="/privacy/style.css"></head><body><main><header class="hero"><div><p class="eyebrow">CHIWAWA</p><h1>개인정보처리방침</h1><p lang="en">Privacy policies</p><p>앱을 선택하세요. Select your app.</p></div></header><ul class="directory">'+''.join(rows)+'</ul><footer>© chiwawa · <a href="/policy.html">기존 공통 방침 / Legacy policy</a></footer></main></body></html>\n'
    return files
def main():
    parser=argparse.ArgumentParser();parser.add_argument("--check",action="store_true");args=parser.parse_args()
    for rel,txt in output().items():
        dest=ROOT/rel
        if args.check:
            assert dest.read_text()==txt, f"Outdated: {rel}"
        else:
            dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(txt)
    print(f"{len(DATA)} app policies; {len(output())} static pages verified.")
if __name__=="__main__": main()
