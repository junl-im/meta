# -*- coding: utf-8 -*-
r"""
메타 관리 프로그램 v1.47 - 32-bit Compatible Edition (Embedded IB Mini Close Guard)
Features:
  1. Core System:
     - 초기 실행 인증 적용, 기본 시작 화면에 작업 버튼과 Firebird 현황 표시
     - '항상 위' 기능 체크박스 추가
     - 32-bit Windows 빌드 기반. Windows 7은 별도 실기기 검증이 필요하며 Windows 10/11을 기본 대상으로 함
     - 자동 종료 시간 5분(300초)
  2. Stability & Logging (Optimized):
     - 로그 다이어트: 불필요한 반복 로그 제거, 에러 및 핵심 작업만 기록
     - [Fix] DB 에러 복구 수정: '127.0.0.1:MPOS_SVR' 명시적 연결로 Alias 인식 오류 및 Secondary attachments 해결
  3. Tools:
     - [v1.47] 지정 매출일자 변경에도 강제변경(충돌 SEQ 100 접두 재번호) 적용.
       포스 날짜가 틀어져 SAL_DT까지 미래로 찍힌 매출도 지정한 날짜로 이동 가능
     - [v1.46] MPOS DB 복구 v0.41 최종 배포판을 기본·Windows 7 빌드에 적용
     - [v1.45] MPOS DB 복구 v0.38 최종 배포판 적용
     - [v1.44] MPOS DB 복구 v0.37 배포판을 복구 버튼에 적용
     - [v1.43] 모든 날짜 선택 달력을 일요일 시작·한국어 요일로 통일
     - [v1.42] 지정 매출일자 변경의 Firebird 문자열 잘림 오류 수정
     - [v1.41] 메인 수동연결 버튼과 즉시 연결 끊기, 연결 팝업 폭 조정
     - [v1.40] 실행 중에만 컴퓨터명/IP로 메인 MPOS_SVR DB에 연결하는 기능 추가
     - [v1.39] 저채도 푸른 글라스 버튼과 옵션 복구 실행 직전 SQL 검증을 추가
     - [v1.38] 일반·관리자 버튼과 팝업을 아쿠아 톤으로 조정
     - [v1.37] 확인 팝업 아이콘 제거, 밝은 버튼 디자인과 좁은 5열 배치, Firebird 명칭 복원
     - [v1.36] 상단 버튼 간격 복원, 팝업 크기·한글 버튼·도움말을 개선
     - [v1.35] 상태표시줄 복사, 첫 화면 정렬, 팝업과 버튼 폭을 개선
     - [v1.34] 날짜 직접 입력과 작업 중 종료·메뉴 전환 가드를 보강
     - [v1.33] 날짜 숫자 입력칸을 클릭해도 달력이 열리도록 내부 클릭 이벤트를 연결
     - [v1.32] 날짜 입력·달력 UI와 시작 안내를 정리하고 MPOS 복구 v0.34를 통합
     - [v1.31] 다중 매출일자 보정 재실행 시 변경 대상이 없으면 DB 쓰기를 생략
     - [v1.30o] 기본 화면을 안내문으로 간소화하고 MPOS DB 복구 v0.33·분할결제 정리 v0.3.4 통합
     - [v1.30n] 다중 매출일자 자동보정에 SEQ 충돌 강제변경 옵션 추가
     - [v1.30m] 내장 IB 미니 종료 시 MetaManager 전체가 종료되지 않도록 Qt 마지막 창 종료 가드를 추가
     - [v1.30l] IB 미니 v1.69 전체 코드를 MetaManager 내부 모듈로 통합하여 별도 파일·임시 추출 없이 실행
     - [v1.30k] 내장 IB 미니를 v1.69로 갱신하여 100건 순차 조회 진행 토스트를 추가
     - [v1.30j] 디스크 정리에서 현재 실행 리소스를 보호하고 IB 미니를 영구 런타임 경로에 자동 복원
     - [v1.30g] 한글 Windows 사용자명·컴퓨터명·실행 경로에서도 Firebird 접속이 실패하지 않도록 클라이언트 식별정보를 ASCII 안전값으로 처리
     - [v1.30f] 옵션복구 안내 문구 단순화 및 화면상 SS_OPTION.txt 명칭을 옵션설정으로 통일
     - [v1.30e] 온라인 옵션 변경이 있을 때만 업데이트 안내창을 표시하고, 확인 후 파일 교체 및 복구 진행
     - [v1.30d] 옵션누락 복구 실행 시 GitHub Pages의 SS_OPTION.txt와 비교하고 변경 시 로컬 파일 완전 교체 후 적용
     - [v1.30c] 디스크 정리 중지 기능, 전체 사용자 프로필 탐색, Adobe/Melon 강제 정리 및 안전 경로 개선
     - [v1.30b] 상품코드 정리 범위를 PI_MASTER와 PI_1의 SEQ 중복 정리로 확대
     - [v1.30a] 전체 점검: 작업 중 자동종료 방지, 초기 인증 평문 제거, Worker 종료 안전성 및 DB 처리 검증 보강
     - [v1.30] 메인 버튼 재배치, 상품코드 정리 명칭 변경, DB 복구 버튼명 개선, 불가시 강제복구 제거
     - [v1.29a] 선후불 상태표시 잘림 개선, 하단 안내문 축소, 비정상 옵션 변경 안전검증, 도움말 정리
     - [v1.29] 선후불 현재상태 자동조회, 관리자 기능 재배치, DB 인증삭제 제거, 공구 아이콘 적용
     - [New] 'IB 미니' 버튼 추가 및 실행 로직 수정 (.py 파일 실행 호환성 개선)
     - '공DB만들기' 기능, 인증변경, 개점날짜 변경, 상품정리, 디스크 정리 기능 탑재(업그레이드됨)

[빌드 가이드 (Windows 전용 32비트 EXE)]
# 1. Python 3.8.10 (32-bit) 설치
# 2. 라이브러리 설치:
# py -3.8-32 -m pip install pyqt5 "firebirdsql==1.2.0" pyinstaller

# 3. EXE 빌드 명령어 (한 줄로 입력):
# py -3.8-32 -m PyInstaller --clean --noconfirm --noconsole --onefile --uac-admin --name "MetaManager" --icon "MetaManager.ico" --add-data "MetaManager.ico;." --add-data "SS_OPTION.txt;." MetaManager_v1.47.py
"""

import sys
import os
import ctypes
import datetime
import subprocess
import socket
import shutil
import time
import winreg
import re
import traceback # 에러 추적용
import unicodedata
import hashlib
import hmac
import threading
import textwrap
import urllib.request
import base64
import zlib
import types
from pathlib import Path

# 다른 Python/Qt 프로그램이 남긴 플러그인 경로가 32비트 Qt 로딩을 가로채지 않게 합니다.
import PyQt5
_qt_plugins = os.path.join(os.path.dirname(PyQt5.__file__), "Qt5", "plugins")
if not os.path.isdir(_qt_plugins) and getattr(sys, "_MEIPASS", None):
    _qt_plugins = os.path.join(sys._MEIPASS, "PyQt5", "Qt5", "plugins")
if os.path.isfile(os.path.join(_qt_plugins, "platforms", "qwindows.dll")):
    os.environ["QT_PLUGIN_PATH"] = _qt_plugins
    os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"] = os.path.join(_qt_plugins, "platforms")

import firebirdsql as fb
from PyQt5.QtWidgets import *
from PyQt5.QtCore import Qt, QTimer, QThread, pyqtSignal, QDate, QPoint, QEvent, QLocale
from PyQt5.QtGui import QFont, QIcon, QKeySequence
from functools import partial
import decimal

SS_OPTION_UPDATE_URL = "https://junl-im.github.io/meta/OPTION/SS_OPTION.txt"
SS_OPTION_MAX_DOWNLOAD_SIZE = 5 * 1024 * 1024
SS_OPTION_DOWNLOAD_TIMEOUT = 15
MAIN_WINDOW_WIDTH = 785
SINGLE_BUTTON_WIDTH = 145
RECOVERY_V041_SHA256 = "80fb28c06b490703c9feaf73ba2015af6fb3c218c15a484872e80b7944ac95cf"

# 로그인/관리자 암호는 화면과 실행파일 문자열에 평문으로 노출하지 않습니다.
_LOGIN_PASSWORD_SHA256 = "03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4"
_ADMIN_PASSWORD_SHA256 = "2e8dc7a001a107c61282df6b5e3f0695a0dd04efbdbd6976ed005ffb10472a15"

def _password_matches(value, expected_digest):
    try:
        digest = hashlib.sha256(str(value).encode("utf-8")).hexdigest()
        return hmac.compare_digest(digest, expected_digest)
    except Exception:
        return False

def is_login_password(value):
    return _password_matches(value, _LOGIN_PASSWORD_SHA256)

def is_admin_password(value):
    return _password_matches(value, _ADMIN_PASSWORD_SHA256)

# =============================================================================
# [시스템 설정 및 유틸리티]
# =============================================================================
def get_base_path():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    else:
        return os.path.dirname(os.path.abspath(__file__))

def get_resource_path(filename):
    """소스 실행과 PyInstaller onefile 실행에서 공통으로 리소스 경로를 반환합니다."""
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, filename)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)

# =============================================================================
# [IB Mini v1.69 Embedded Module]
# 별도 ib.py 파일 없이 MetaManager 프로세스 안에서 독립 모듈 네임스페이스로 실행합니다.
# =============================================================================
_IB_EMBEDDED_MODULE = None
_IB_EMBEDDED_SOURCE_SHA256 = "f70b55b043525882fd54b6058597eadf7a39bfae9f88c7f9e5d33a4a3ebed0d8"
_IB_EMBEDDED_SOURCE_B85 = (
    b"c-rl~e|Hqel`#CjK1FA|UUi$%cqEJs!m?KgVf0ua&<HzTp`A0D>5*m`&B!w&Kp}b$w&fgR$P@eqVmT3xyo-&U#U~iBLr%!M=e!@~"
    b"`BO9c4)49Us=Dh}_w)#1lXrs?nC`B+Rdwsuty{P5kLR3$7Y3YSy;P|!3_B~W^1wlS)0ax6`X-JzCn~jybD~fyEcgxQ{9xwgL(YJ+"
    b"+^8=!{AROq-gm0?0#<ce^+L1d%&%0crM|w|_Ft~Gf3xXq-@Dwo^$>r#Z&zxi`h}+Riu0nge`sL7(sFh-9_@U(;k5tw_0Gqe-dx|n"
    b"9{=eZ%sAWMU+aAKg#+zu-~ZdNb85A<Sg$$zGY2z+S;u7^@%o0K;DfEs)=g*U+E+X8-|pPGJly9v&hn}=0A&aE4><!%&T?hhsnnXS"
    b"Lbd9o%9VycUul$@?^Z`f1~WsMY|2TUT0Px5Ffwu=Gk73#2%eW$d3nD<Z}(@0Qhoa~&iGHqoz4fhI_uwBnmM&PAu2fo1I4OesKLLr"
    b"da+)EMwgt4BYB*aJk3U?x$GDF`a1vlxN~b`*y&uo-Pzi7LS!=>LqnZgm!0;t%bgG2a{wXjzpQsYx!zgdblMNr+rM511l{c1dbD%%"
    b"Vdv&!XXobE?W<SXS8r$beop#kk5w)@lNBHq8o(UR(qJ~b{p~}ief6u(=DO3lve~)!mDBnB-p=o?Ii1@dL+@_1zkcX+es{0)=yT}a"
    b"2A2Hfx&y;#|M9E#)w@pT&ic-8f9dS}VypAf?VXPvwZDL2e7xDYx+x6?rnz(fzc^r^O{ab5HoychTkS6%Zr{J=wBNhcet)C=(G3U4"
    b"1wRD<srdaXov(id6b<y@bZ&kGh--g-%h`V*yVQgpT<&~w&ukQ?JM0wzZr{0r<M`+{%)^K6tuMA8Ku_Pl-F`spWarm+JAb_mUvU7?"
    b"X8ZHa&bRBlz0T(2_SewF#(L+oySya_5ZAe~!HR#|xw<7a{Su7#le_IdK-mwzfo?nPUw;Z!5OWL%?duze*PTx{fkL1^A9p_a5YWHT"
    b"`4rmwZgcz3kIhzgZhp1>*A3{-mG=7&rN$0GW1p_K|MOZJrwn=w|8BrAHqzL-)A^4N;hTf70(1l|e(>JT2b&1IeQyJ>fQ4W&w!ge9"
    b"!G9Un=%ag`&mR)q90YP#2_=nP>TCh|Y+VKlPa~|(t&ev$ZaU)^m+OrdR&RgwMdub2+1!E-O29R$JV;c@s$sW)K7qPAH@*h?*`RJc"
    b"#KqM9!!MooukHb6ch>K*^@MBb%!C6Cx37L@Z3>ByQ#PYnB=E2)7!VLQHSqoA_V?>y123}KgB5!jh|}qO|8@J<*RYB9y|2|KfaG}Z"
    b"I9wpR-04YRZczR)M-bLz+!59ja6iD``qs_|w`huT#YSbhg%gJZ>TF$yzIL|WLjwF9<_0M8_wPwmCW`;>N1Zz#Bbs3#r%zQ2mD-Gd"
    b"u{B<*FyzC8FaYg)H@5%#2JxfceU1HuZoyY)=fhtK%2@xF&(-$5P3)LLXnaBubDckb)%gWZJ|VOH1&o6uE*LEmQrbCrW^xj6_Yf$E"
    b"<^`7P@2^MF*DD5n;hMlD{Mlybvu`>dZU}NqPF1fERqcFu4fn)HH(tz*PmYhx0H?VJJb;rKt}`Sv*0NwG8@TMZAFOwN@hiaHx7&Yy"
    b")V}q&^E=`gtamDbotZ#(wR00OeXsME4VfFlyZ`$(u-e<5Ti2w|o!{N)-2VpY4tdDNBWLHm>p0~0*Ef*Get8!L`peFjw`icZ*O7OH"
    b")HZQ4H$FY{;+a!NM`y-gJPPBQ8OJHye(;^M^Lwc9*>xaZ_~)+Z?FKL=oWC}dV6_RqjL)~fzXCJIJ7!Qf&|CZS+kghAy>T5$o6$4w"
    b"eXx6Dd$1IVZ0)TcJrXuW%Lh<_%j(yk!c@X*ji=ptue0?rEgx*)x4%Sw&36!*I8OC46Z?MMU|q+!xBv|K9@Jx```J3NLy}GSvc?Wg"
    b"){E!FLV55IcW_#uFrVMh_Wk?ofHevHD;e53uWZskK=J{JIgG^Gcdm(E;+FE!7o4I1Oy{%DktBFIL?-7=TkEhirCC0hp%sJ!ZvW+q"
    b")4ux%(A)WhFvxMq1d8qN?g9d&?j6c-%&|dp_^`umT|r)t>x|Jsh+h;>wr<j3Y1^>U!C*GyOdmb+Pe+gB-yDAj(Sp35t#By)Yp3)6"
    b"Hz*8k-@goW8@EnT*6ph-5l?BZHpS0+@T=HbUG{^gQlaIyDocJ)Wn~^D;vxvd!5f%Cza^d;LCIF5Q1s^u#dE=n#fDGvb6>epUji|_"
    b")&hoEt;{>3W%g!?N#Lwhd8Jlt)$7%!D70K?v?_&aU*B^;BkQnFJIEf80<OX4k88Jc|KZMicl%n6RT4NwMM;Qt3QeaxPajz$(kEW}"
    b"0=$BOwm=fCh6PFH&75w%T`4X2t)NdYm?g&Q4PSgd-AX&BX8?(fG>E_NwsMt)TA>Q>a+RO?_)n_=SV7i#qF(ax1J)j0UanS(g;u3r"
    b"!|H@Q_%SvA?|!kx0afcQv*|ZhDnZM~0HsiAqDVl->eYG!fdQ7sRvJxuc++3a`R}gywIcTA6zpRy?C9wujg{siR;pH(=j(+=sn5Sy"
    b"^kL_lAlT!LM!mrh%qS*v0R-`CHM7$68~cYcCxAp?8jsX3zU^kyPRc%6E_FIB&wz*Qyz|K~Iv;(<X*LDbsX6$Oy*QZlsMSWH()5uG"
    b"M)vX#z?;Qw`Gd>Im0=Ho{rR7Py~9!C<{TUc+c$0?FSzxH@6~(*-t%tc#-^txCy$Iy=W{dfOpfP{kB`qdBMz=!9Q=zfAXfo0r`_R("
    b"6Li^m;YBKN8pM=(wR)t`7(VaAiYXSV&LwBQ-YEHvVW(EF`G*}`oC}TmO06{PJXapX{|*D;ms*R%&fw7U#ly~0p|Mb@4LezUSknOy"
    b"FBV|NeWd{z<b0{PzxWD3sniA*{mQ~(YuFhgP^=#V4PXZ=&0*)|MBs-P>+n-=<j{e_fx^qS>V;BipjxRZ{S)1wUH~scmID<Amg~(5"
    b"uC!t3TB}uGQa;uj6~Y3;hOH?myo;t<_2mTZ=#4Exv7bSWq!TLo(aVggZA8r}CzV}HX$XJUld5!)_aqwC4aC82C$+bxs(!hZbXs8<"
    b"(|K_dM1Vh87V%7Bo^3V5!^?%556#ni{3B+5aQPx^!PQDBoSUEw5ZJIYFo<2HcWZqCSQ=rgFt31=r@$|kvq(O{*CK8n@Zmt|<<cwu"
    b";o$u;ObO}J4nR)^0WZOi!^EbT9s|$jAjOh2z3#Z}`|CR&J>~<a)B102cYga2CAL4I9>5bQz&{Le0}akWg5l7&kPZ)Kl`myL|3DLV"
    b"SisSs^2LI>QW5_<tQ8qx%z!U1{Ucy^04H0ed0Q#!xuuw8K8AnN^sBJJ`z7a+jsTj@{js&f%Jyl!uvlsNI+8AM4l!S^maGGyRt2i|"
    b"zjWweY2HE@Lx&D#=MR|x1QJ7Z%e}CTf_Q=z6Do-w@DKV24|6ai*gi+=seSdoKmv9ck-4W&fgp2a1v*jlxU4TNH5bK^KRsevr}g$#"
    b"RN;t|IgqN?H#Rwy8_yq^ImvcnX%m(J%UzUNvZdn#9A6+G*P0;B`nA?!1DCIq4;BxW4#&)s`l(!4s#I5pozVu!#)qwI0N0H^HG(7$"
    b"%HQ~c4(2VWxTcR<Fz=XAK36Um;g31OVs`(bq4_Al%cydXn0X2GA^4-s|DH>Oa8PAxoL|FHd~^HHkAyV1=Z%&8vID$650ZX0KVNA2"
    b"`Q<`u(e?N-hCUWrt%eKdwzSg^LjTYFT7TL(R;V_8UWz1RzqQh+!I3V5^)sbPqgGh*UGZF)ZxUR9lJPJ4#T8g`Ro`P$wGW_rhLq2j"
    b"D^)+A2N-=vMq#xaotTDoVjD}}@rk2H$4~MS0?@zLD>XMYHhlIh%KDkgd>+o7g%p5;QP=9NprC&dPDxES1j2_M9QN=J6kaNv^P#s&"
    b"$>2M{gd#W+m_Vn$*6I)In&+8wexv4B;Y5@3TgPCSqc8)N`IVO6d|QH!CzI?D$041QhNT4sr)3y;Zf0uwo&2#0Vj{}WWjLut7-GG#"
    b"nyJ<o00ZOG(^J#=$*DK26$Q4TnvW->JXFfGF18SLV`rwP$4}1W$Id{*C-O&+<WG&x90v#|fiv};J~IxTIWjskc08Y(_*aBHn9cT$"
    b"|Mb+<^i1UY$<gUI#`DutZ|7%@Ps6EXYVs%)*q_x)jEzrDDn$SW7DBZO^fz~Ea`c`2%=k~~O!F$feJ$08T^yS_d2)PgCO>}iEg1CJ"
    b"oA5o*8)T+YTLd%&sF)r<GBJIWioH4hP7aE>sWZ9p>64=;#*v2bH~tHV6R*amPMkV36Bao>m7Ag8fGb>j7aFiD<vI4<rRG8&wGlP~"
    b"Lxo7b*=j(mLO+rTe$?t0TrUG(%lPP~o_}ZH`K5v9OV0Dhho3(&{CqAIQX*Y=<)JBn)bKMPG`jt-&i>o0bNgO@4HkAk{6FYNQ0YRY"
    b"wdmBBeI%QZq+mb=7!@4j>3VY{Mc11tk8~X>eU~#dRJWX(y(EURHs@Rldb4)6mWm@~#1<BA1lY1+DYBmzdhBPaYiEG!^F;qH*CF93"
    b"(!2sl<@x&jzmFi<Kh@a`2dpmIC!d;G0*F%-4lkS}iLWUmRza)axq4>Uxdbh^N;S`ftjxxYQ0xs`%LRJB%yOerYvo(>D)>x39~8;w"
    b"QT0>xN6Inn4WyhGoC8^BpOez)(is<k5tY)uMJ*!|kB!cZPC76VZ%mwg!x32Y*TkA%sMhCUg9<yy4yc5YJZ=L-MEUcD>I(lE^gY~`"
    b"D@{D@Re>6%YH#|hq&1sBby{O(xg~ATxbx<Dql@)Apdm?n+OABGA>pUSrYB}5#$dFgr%pLz)1$fLDG3;>y~~C{(ivZx_e&*^$d>9Q"
    b"pqg{OzYL7ocNXi-mQx5-l_3Q>*nqQAD*{Rv{8EM?yjdvw*khz%*SZ|J%t2&nU-!I3>P+n%EYF(5bb}0jW2KfaH1mZL91I0l0?Bau"
    b";pO(1cRQb5$7{fyo11v#Bys-=-L>C(#4mi=Jr~|V+`mSzfA=+B6VXl5{VRC4fHy3pyAO5h;yfV96+hAC3f||L#)@wa87itWM|07y"
    b"qR27PJk#_WqqR|aI5v<nsDx4?!>kbhfcdHNpi&ObpG{r@ex9El9G(lls}kcbpw8L^Q)(tV=gq;gSDKZ$f1|KOy$Y@*GF8})hKfri"
    b"RNJ@+US2fKm1+x$+cBNPf5)kx{@bq7P24wtg#%?3nzW?EVA8w~X<lS7sHVu8$ck9&p7SaQOGDZ;q8{6UGbSzLvO%iBg%Vv_ikrXA"
    b"-)^*jvkB~*L0(Jg?19a95@sp!5VLJT?Yvzaf7p^j#EEVK3@)Edn~dLFt^6vUue%LAthfL8*PY*92`>rG)-GwhWi4gGPKnWwwT7ht"
    b"-Y=+c!{O?9RL4%zh;<I0#;Nq^5vQ~DG2W5y-2AR{^)8-GJ9plDI)_p?#i5u7$gQ2PH0re_A4s}cIPaJ64d*H4dIPqF)wDx<2vEHf"
    b"l*qt7zSNZY7c2{2tVxSUMI|r<-cn|{zU&fIlHOvNPFQCa%Fn?<rw01^`u;_`SHuxPf0pZwLSr>AZl3Z`s^%A4${529gbh);C**hA"
    b"WJC97v@!xZ-F|f0>AZiJE|agf|M=mHOm{%$R6@T=y9z8`G<+Z;q_4sb>jS!^zw^tGuBqXj8|yf~>yOBkYHPjo$v5&HJl&?_JvZr2"
    b"Bk$D9m0F=%T@}V~q4|-1$u5tXgj(ClOcH0rJOk1%0rH3C354AUC(sl0frMe6-_|r>$nF6e^7CLjh~Yb|Qt?8GosXeS`0XZLxpHkf"
    b"8%H-3I|x(WHi<HI;?z_wkGpzG?E@bq?uV?*ShWHqh<j&hP8aiI)fd)|OFb$smMRUdZ862}E}Mn?N7^_vlMhm{GJCh3Uq5XB>PBG5"
    b"W!XjenEFpnogD8cZ4Y2qzJG@v7aC0;PCbQXvnNp{XBj|5dVdvU)7oIaQg^lDS4*L$l&y{7s7VRQQYq1eGwNduC~Y@07F2#plg6!="
    b")LHuun1eEFeSw;?xma(sNUfJAtzflYTcBSysh;ccf-(*)q)1^|+ChT~(Q6XKM(Ty68xxXb*rkN5K!Rnqyxj21m5aED&%&SAVflo^"
    b"t1YjzM9lyQ3|jooG+Tv6tBKsyWpF&&#01cNLCH|#y;3gwjXbLFQO7p)%F73}Z=p0>Z1{zipI@m}if}&5v(K&sAw)nhb%rb)Xgc5U"
    b"TRALo3c7O=Fz~i4MRUb2fpEidr+J^!j<r=j|4={SG(!b!?6naYo?15<5)jHhXVBA{?LH1`#i((_jwM_vju=jcNhkWDHz+v!((oK{"
    b"jNnZq1%*X=llIH0&Ye4GDlcw09$ZEj1-97XWD$&GP370dFhiD5nrHlAezoN{UHlnpNf2%L#yAtxmTRnR1!p#PL(pY%2@9xGW96&{"
    b"!ZW0v^WFYJvskJ0dwmxEdWKQfIF*zPpdya}-L`5;*FnPxI<YigY{HqHCaO8o4?A47Q1tt~zOFS%w-{Nq2jYMe1}6+jVimN3ZQ9AA"
    b"mmYDIjbA9S3nV<ix%f+>9F(|(<`e}3muXK2nw14q;un_>y>uugoh*#m4z;oZG9Kn-eXRIlQ^-mqD`&8$s9I>6q9rGdqkaTw;2ES+"
    b"lU96!EnA)qVc>o1Z+NpE%!3%xnkiE8UeC_;MZyx(${b>BP`RmH0E*2R2ur0r9H5%G;48IqT^y8}exXrZr1eCaosc+C+&qP@RD~r6"
    b"Z_%1(h4c~p$PeWYNGEc$isN29__7yUkqs7ow(=KVerf*@lL_RrNIwVpHh$)-0+wl5MPfnHXfl-=$m}gNWmGQU!g{b_r0iY8Yf%Qz"
    b"uc0Ujz3>9s#=B8EEK7}rU8vO?OOjlJk430p+`u9fPup#wCc*V<T}Tm&WD2E{i*<}GTQpT^q7X_Ab%9r?R-jZ9Pt;}o!V>G_eF!U("
    b"!6K=cCXo_d8D3P|eewydQMi!Db&BKHxJwKysxcB&#!H{dvTNP`sVFqW%LV(g+y5M1+a2!rJd=$Wc;Z^jR+CP;2x+-mX}PHpSj?u_"
    b"Q3Vc0r9Bjwhp>5ioXyUOu4Y!2mqFs80_+f(duuwCuqS1-t;iF8pg%fjO=WpO?98m(VAuurZ-1&^{7m(0r%da9%v$F_-Kc|5un36g"
    b"Erca{=6O~S27ST$af3S6DkNeVO-I+U3Jwvc4P)Q}tc{UN^OKfp^=Xn+nyWCF;tuycL&XLCaM8X(TFbOa_NEl$gao}V&u4f!b>i@D"
    b"XrzB|=#@+s{u}I9^{S!=BjShp8I{K){keB?M~{qZHBrR6P;Zn*`j-mLmftw%uWBW@8eoK}0MZt{JjWQ>#lv5jBALUx%J~-6$*{pm"
    b"SPS)m?FZ|fzkEa1jqB)6#<lWSHyxR^2_ID^NRcds3U&0HGp~=>U8G|-+hB(FE6rAYNf1j!L9wGrg=3^6j)!PMF~xcbu;=Yoo*5$`"
    b"4hWfJtS#qQ0hn|Nqz?&xv{)mPdejwS^q~3$bL>?tPK6!DVki98V!h-HI&MJa!veI&N5s`8q%BI*35XjTSfnWZtb`?#cVj5PAs*Zb"
    b"2=NKr1|v4yJ;A2^<cEFtc5~{m4a`LWkcQ=jgd$q8A4KFa1vk$nlFwZ@e1`{9crdRa#2s_Ws>-S~$=AJBBv5HQ^w=+F;cIXX;z~#_"
    b"!#mMWXP1624ltoJ8ng{k#BDjA%W&9zws-7Kq>i(Q?<BjY3f`4mY(*l-et1_$f&gNNf(804?*i2E@de`*sEivh0i}VlTKRWZeAwDZ"
    b"@8WVhhhn|DvQ#5|!bmD5TXf{f4XReCB2Hj~$+M!aRKv8m40Sru_ggyNj7i6Sxr8i6S7tLBB@5#Yby8OXU2UlXa%EwatjO{p9?K};"
    b"z(uDF>pXoNT;rrSf%kiPv5#~3_)fwoJat`VNN6KeG=slGen`Zi3%MgBW{0EktWX7Y8f`?W(|K%Bpq@>)Y%E4yA0Z3%s?XdpCa^**"
    b"UcI1d1_Y6#(29GymBD+T={i~tNb?5cV~rwykZG$pih_Z<Nzq-e3(*M}$LbBA8Bx2;84wOE%+$Q!Q-}yF^vP@imjGEi&}E)_Eh;&t"
    b"@)4k%3|y6_jf$M~(NMhU<7Pyjp!Jo7MQ7|3EbAB9Vn!(p$~1xPvnr=R$|I|9vNH-UmGPlit;1f1yBnNw8-CHRocBwHE2nyosjf4+"
    b"QpQDAXfz6|<`QGuSb$mn7M?l1$MJ{AI}oM^RF-d0T<f2BFW6?d?t&Ut-Y1$c3i1#5kG_!P5mGVIvP~SxvpGdATR6kQaL%taR~ml4"
    b"QNNI9HrcTAb5wwU*ho8MA;ZVO-lv@c?dmdq0<uCoUyaaY(gu*+ipUSo808d?Dlj&6=H!g~0*D6FQzx8DVbg2Q+sDVJ$7Ko~abA~{"
    b"Om5Iznl;3mtI_QUG+Ops#YI?4t_O$VK(vO>uR4Pg)sPKOAm6CRpmOSxH1IVMnFfPwpo8|k|Ho#|;-oYftovj@@QdqEzkPk9^U0O%"
    b"Z|}9=-*A`@3wHu<U*9C)fj_%LoNGkJOG-Nug#^y9!6q5jW2L-GlU(wve#<X)pXI;%iT%lllTAFcBK!lhDhk6f(BwXJ+V6kWxrvvm"
    b"aWl(ooYE9<<IB4+qiILD`BMNEia)SLmL4K<(FU4={O(4#nPqbCyVZOZ_<5sHRrdU@B1#H(S7m3G_I+7496^^TvwDAjs!w@N!Ini^"
    b"0>1%3)lizsd1&0*&rLW<3zo-jH!0ML%l_fre$JUhFDT{<#mctO-HI9RHeruhs-S~Vt%>ogDkb2WmD)npA9#1Aj=p3~a<*?eP}~{7"
    b"U|>tA)M&EJqS;y^Z5&sc&##ojhe|EaAi=B9wypwCS;k>ei|5xwZ`ncW!XlnqD!?ry)lU&m@2uEtCA96RF&y*vxV_U2ApJrBY!B$~"
    b"@6*+#Vb5?-2z|uqALys28k-+@R3-1{oTH8UGE-y<9Kd*6%(A!O)cgzdt?A<;YSkMV^-?7q7c~=%M%ZukpKYA2SqxKPG$WFsB*${5"
    b"09z3VCH+vx>!RSrWlBQ?f*FniR9rOlrz(~>UJMuvH{;D>VHt^qRUpy{$cYHZ;Y%uG)RuZtlifBH3=AdH$;vdR%yeHDoW`K7|1hTv"
    b"8J=eM0?Po+X8O5mb*1b@X~VIoi9uRN0t@)y=@S*MtDZ&?F~z)YUy{xnowjsVJx{@Bp+cxtT9u#q$edgZRiRvN!;7es4H^uN;NJo3"
    b">p#0PlpVrrQKEV6{UPyQ>BzfP){W%`E=uSH`Nz`H!!JR{Y70`Qgxo7E+9Lzz;Er|Y8f;Y$+uvX2I}e${e}4m{4b3XBeQ#su(~V)r"
    b"<vU*P^kiCu+Yxe&fZzV(hh9c`q%BbmsPmBQ?<3;y$m3vM^aaABJ`I6H+u*kkhx^qzCrLN-v1+8wHuvGy<G^16un>n8B^<qzZ+L`c"
    b"lCt<)azJUEb+&(0F*Z&~xzR{D|7&XEq(iO0F+FwWlyl@A_H^dt#1#K<eDp2!SE1i<yq%diiA|;@AaLU4WsglwJ1iKLD8WX6ZoJes"
    b"j1smGhJt<gBnDWht-7uHIlqPsn-|CHv)~=?f0Cg-=Ny}u&dt1-dvoFxMpxTxKf2cW@5dC441;;Sf3I`(7Be=XKvL-W|CfyyJAb{~"
    b"{=;LEgJsW)_MO{1H$TP)yzKt%!}iwg&hM|q(g|M-i+%ye%;$~Wr!nb~F4ZJi4{3q!T#+2+UF!bNvHRZHc_=Hv^YE^%-|c7DsbMqt"
    b"*3;i6z|~TrMIr$7fPRL=(dc(yuQa`XV?+i->Sp%6?!mt}0(_hu9r)Mmz@hv<&F%C0m1@KI`Ssz^9Q^CO?!NvL5|Gc%|9oot==e1J"
    b"J3aMw?(Dp$fbd>dfG`leV&(;2wYl%eJM_pPWM1%oezy67_fOKjN-#!={`d-_5hg$iM<H7Ls>cd`<AsKnfHMM@K^?}ju)=tE1&Wj_"
    b"w7}W*CDL#JL5EH^@WE5SCW5^|E(zPn3;nX8b2;F;926Yxg7()kFQm8=wF*d9S;-Z|d#o7Siu7dh(xwVb|Ik$TRdE>(A0;wn<EFLI"
    b"pYAtq)T{g=676YY?!bY1%PZ9?qu@qLA}b`uj7(;5FhjUFiJ1v6(!fR`3e`Y69AL2h*Q;I}%E*zNBmlWKpJzrL#cE-tiK10VEWjY$"
    b"a>}_xbhMTtE=eRsvbS(V<)>Ny;&Q_v0qI0KnsY)e3g5}mr?Ew5Ai*K`k_2uo?Of6av!<MWS*O=7(Rx4*)W4=2vw|k%RTQXtxcaJw"
    b"F~r0{K9m_ah%WL4^3bQ^)ADw`an5fv_uhwvd^4R1kQ!JME)S<BOw1~^N^{XKfh@ehB#baho68syD&ieRJKW3A1?-g7tMD``7KF8;"
    b"<?>iRw-pUX1OS=QdXs_kY|EXU19Cn#Ix(5D-G;_EMv&ksC=F?IdVF$p1_X^fy1p~Yl3(W}#mZX~<8SAWOinu!ITlfL^yE>;#V@&c"
    b"ax>#6^2a7e-v~Z}7@~iIqp|1ECW1na(Ym_GWla#0nL194@GL2A3e~E{m5A7z=COiUVEqD_0s#<{`EboBd=$cgesB!cva(9nZeDNE"
    b"@v8RcYJY>1qNJDg64C^N0CbT%Gd4D!lReRUx{ObS3&Rm%_I&RN2-E6IVYT`pGlhm7lQ`F;=yyG9J)1ENUx?Ovx~g1_BEVS0X}lt|"
    b"@(4JF7$Iy~<XNty6TwC|ot^jYV*E`s_TVvfx7OQN@0tc5%ylz{>jb<9Xs#~yyCuI>pj)e`daT$y?#nT-D>YuQSYKLZx?Nl0pmC}p"
    b"`Vla~d>)9RmCqA5Oe4EV<K+n3IY!VmIUV%mXZ}c5c7k7_Eh!U#khXIqx8TgIz7C+{O`-U$76}_9f$<_5ZK4yd^d6W(*3%lyv+sE0"
    b"BnKTCKTk$aQDrmCoHM`(ysFhNRQ=L|&kE@qMVI<TWHeQ4r3QxSY_@`k0_vvH1uo}CsLXHj*}|VBn90nH6)WXA$JK?&C{8L@6HIN^"
    b"SZlF2@y*#vt>j;1N>BXdyh;jH>Yyrs=?tEVOP;5GZDq-C6ksQT{-{;v3_}sQ>k_^$6e>*iS*hr=!L*;G^I;?@Psuc!CBLNm>$5X~"
    b"GDp~ko6TeoL<_}1!~oN+_=k{26do0_d}90PgUlm53kNY4WWWTYGZ_Xc5<=R^T48Z<M+$J*B8HU>2TseUN{WwAOK*2pmjsT`_C@d>"
    b"VYIDbN##LS(^?!Xj?N_2t{4^G>6BXlkb#pQ0VV>YHV9GJv|*GV0V4#dlFt<VC{n;OLk!BVpv3H4q=Y4v{6Qrx98Rd-ZLm_Iuw@df"
    b"w!<>a5*O;TE@)|Ac~!YQOfJ1jER-GhflbH^TVmCTsfxp6)zWa@6zVgIRgVr{z+4fqx3>N5!`)C@GLUH}c-s>h?vBga@V$hZPHn2J"
    b"LM7=ntfvGLsX!z+w`bGFc-KC5X~=;@U|-rXDC|}gYmsF>jRvT-$T724<Q*?!(aG#p*_li{S(i!=lV~)h0}Kk7b(dJk5z?}RsdX^Z"
    b"k#mVKf#k`vM5w1wGq6MyJmRo2yj0R{k3$oyg8-z%;YeJjw{x6ydWky7DFgZBdixJ|haEF+N>5@yFq+=>ezlqn3-PY`R%!PcJaBe("
    b"%8!^pAs2~MLb3<`Q_#I}d;BvK4zqA{PE;<!X8g2tabqkb%Lx$FsiEQU{KK5M&(#|kj4+6I2L*K*7vG^>=852&@(D>I*IKRmxkVp{"
    b"BSqzuK;t5iEDuK<6H$AOwK6<RwxE~7nAa~sSr-3XDI&*Vwgj#fv9;x>O|k@=hr)G3fK>$~c7!`Eat`TQ{16DOlv2I8!kl-21)qTr"
    b"qvs2iDk_j<S5~~XSS&PI^e}?oua)la(vAsS?!E>aEB1TLXobTW*0>c+BcOVe9a#e5meL?OE;i+{tGaRqYfG&mz=ppESmZ!VEKd8q"
    b"U{NXE-=!TBcnlV?qJ%|!jK?C+0mPB%Vp9PYv9^UK1&Exm268Qh%&x)FN*`*06gS4iezwuR^|<~1!|g}+L|34)aqpzThsPXWXgGr$"
    b"3xPnReYOc1&>iFx<2A%{$<?;7xS`dTSCfqmW2n4;Hy9PvGfk6Bf(&iVz2R7?O>mkCRDt--D8Vg$piy+&GlHFj7>>d0GWzr-MD6#V"
    b"VqSsu|CGpvs#`BCPfHnfV8iBFZD1|8c10X}u|U}5jaIArc#V<%@vHX7*Ll`DG1Q=TM5nm62w@2Y_nWk>PF89@vOD**_?0$xWKY_X"
    b"!%s{Z%6jkPZ*xCpWFEbXYr8aRVDc`($}kVeQ}rgD%jF&m2JHr{`dRO>k`d5V69hi<*bcdmE3=|!vEQQkbN=cnOd1f^HU>y05M;Cf"
    b"%u-H%l^H|UJZw9^EU$8XpQ<=D&x+zsL+uRfhNR+G0h+3Q?)^9t!QuPNeSp;%j=LM?N|9#0fd_8Vm}eRo-8$5uhc+Sr%#%|#aMKc{"
    b"GWU4tULRU1g8bWJx2(<CfkDiqML)9`-*r%KNtEP`^1|XtD=&h~&d&Dt&p9uI^|4ENx~ah6!>;Ior`~3mogUV2o$;1QLRHXhi_MIN"
    b"6}i*qP4z6mnVW?YbKI_;X&y2E8_*AG9~qYAOR5$ulO@VOqTb0^#;M!$Qq6rBxva&lVt6m+JRVm&s1UhL!d6JTJcFjOjH7_T1-x)M"
    b"O=qqWddP`)o_@MR9#|KfAWMOgcIwM4)g2plH~^mt!?3lzi`6r3b6D}Gaz=*3@mPInxn4tK`KNU<o;vS0s)f}_mTFuuVMP?QT)Z-5"
    b"$X<)qD^?w6oWHb!oEGR{`1WXiCd^H9tll_LUupWp%9=vU<8%davYuN7No?szaQsc!Y;~mwE!nDt4&#N@`U*0M({CNAU!0^TO#{G+"
    b"U?a3;LDx@E5~U_y2J`>fN{?163oOh9bcr6ueAHOl4(gZ^45$%llTVP=iJ%1eUREyprMEFvl{<7W>pAvPvc@7lXOK;IaDKjiQA0}r"
    b"-BU`%j@2<C)0Dw!)JINtdJ=!Yv5lENplUTR#?55N*w1J*1dt5PYIzwgs@BGm!Aj10^b+N!i$$bJuNCB}LVb=6yX<^{;iF({M>L$`"
    b"zmF6eZq$%Pd7T6fWMc{<pM48Xg?RYajvYqXY2y4UJsX8&{AtFO@+hQ?f<t<?E-hu$fdq(Mi)?6kxVX4dJ7-sqi40>(e!&n{DiuZg"
    b"cw&+kA|oGK>rqr@t0nLjTTy2nA&h_!V(YW>bEV{~;vB=A{T?0&nltbW{g$QQWlY-|C;Be4yskvG?5D=7c!5m0Qmsy7C?DP|{PINV"
    b"*pPP)X0zd;LCkCAypP+~OdXEk?&)KV(9IX7Ovx`U2d}<I85S_%D|&}KcnBx@&VN3}aM<lTS1`WLN4K4wD|fdaJjRsAJHOZxx!FFH"
    b"%&DHnzR1#6wJI$VF;hWqdQ92f{=;32-i<k=Z-1Q9>X}vv{C%N$E-&QULG5Fy-pa#%xlHw*WP?_3aiaj_7V8(@uCx|`c2UQ09)0i^"
    b"l2*3v(@~X=)r%|5Q@}}zt62SHonDyb;#d^Xl9UWCxM?()M`K~W;O;+=c3y)2AAtW44IS_fn-vXRKUEx}8o^&LMOO{@;2}A69{$mo"
    b"9&MGeU5`iwsCQM(Cny~~!p$(EAH*>CMtB<BpLPzx^2dK{<#Wr0BHD=$c^VDVGRkWLgucwY$T}K<C<9IDSq^P7fr6)$B_J46@cY2J"
    b"t9mz6S?RVorbgmU(uO8>yV8MD$v<H2ld-qxXz5l|?wvj(g<55a4taS@G(|fD<tW!^!B!RrO85BZ3sqQb*)FB=Z|s~1633>!P&$tq"
    b"?|e|&zB$s%e`&U$NO6h6L4~}YqWAhWHa?f{_SMQ#r8P2iP~!K@E|8tG+1$c`GLE5}?yfulBlCVoGaqUuDln62vPUmxhshjukayA<"
    b"a0V&CP3r$#{!-e*Fn~P{ctsd$@{#c?@^Bj&8MN4yN_!T2Wx<jcv13Wbvh0=BPFC5+_<*QN_#WyF8ufs`mHdWovRWwp`%1HwBZ)@0"
    b"cNJNcjV~CL!L%4&L>*0^?UqC*$x4%UJ>Rt{{0wSG_fN%^)}URxk*~C;yV@HJEbct-ycC6^ur2;dYXAV@5hRtt<Y+4FKEvQtnwZz*"
    b"uq9EPmef3P>jS!v9k3XC==_jCSyKF5(tEbHeQ#4_ANYU&>~y}{-2U@p=aNL9!|6z?omic0)BueI)7zlJF_@i`=1(GGZ3@|jFP15L"
    b";>_D1V%xbu)9*$vCU(9>nKLA}i+t&_Z$ePc(2<Ljmjo_+WaUDbtM>XV*?b5<de$Lug(s}Ri)m+7!Wc4sKq?+0Y^%y#o%LnI3|^6@"
    b"t=kGeyG+&>-m3T){KnBrp;}*XPqTlYnx^gTO087CFoX1l*WN_#=mo#^h2tJ)$uzM~UdrHwbmn_G3+(x&tf9J!73Vam3h!9X!<Yk="
    b"YH&;CMU*5pgI_33)vBwmMaowS%5uDtn;K+E5VZ@<!$xZMNM%bEj+2<u){VH~j1Z7ScPwD%TeuMllpPOI<|#$U%#sevK~8EnMP5C("
    b"oX(xga4f|uXG@*#I=tun;w#yg_iG}lO=i_j8l=inERS?eRoIIn9JkK-B~|2NDO-`c?RX(0Hhs`6m%7miluR(xLk9{63NJssp<*v0"
    b"hFZ58a)i?_5lw(LFQQzo)j%_1chE}$$lh{Tm=jzGLE?P@!E2n4C6Z86V23$%y#%gyk=b|~2~*QXuXwf{Qg#I0dojxCE&@o3XIN($"
    b"3MeeZt-sMfS2jpR6hzTVb>H$$=xhOFd^E;#DGO)>R1F4hRAVegG?^f<-<k1RNxs+>3(RoGQIjP{HKH4L$B%=0&m+EJEI4Htft@9@"
    b"y$x8r#W-Pidz}uM*`##a0fjAaL!?@Z(*h;fJ@%6pI@)m4!jsA+{O_<VqmiP6cZ?4`=%~5~)j<qL8#^~LrAkv~Nim2Bep`<&5v|#z"
    b"zp!zVG%Pn#W-&f+kf%<d3(e^O5t&o<<(1{|b1V=LqH}%?<=pd?7U}u$)kLkyU;2@?3rzc{GjNt}LvB5oE&Y=^V^}t3%21>w2^-`5"
    b";ip)vwu(YLZv|^!TAx8eFs+TSE2pT0k}jszDDX&eQjbACru+^puane1F`iT61R=AYNx$4mRuY)hRQYXKBzBuL)+ii_tMv;g#A;rP"
    b"gl%Sy5_UMl%f>L_h>CL1QKL7ldY)Aya|&L6c7Tw^@?kOjz2;<vL#T`aR)u(E0Lc`=L(I6XqC{6X#b@xW%|B{9ybCQr^UR7wK|Nw!"
    b"f@xSQ1hs?(W!RlEs>vs6%B9Y(nNcJ^h~?!<7yNF<R&kwUK?2o2EhB#+Q)+S5X*$gMXi5c(6+_YjQ+d;0&5xtvkuKKoX`1jDJhH%j"
    b"!Q)I}KKP9{6|KU&#m>{uR2FKmFS?O_X%W2|84<uy@9huA`_6?U*6#h1O@?Mu*4>A$(xfDQMLO!Zu8-D56r`pJUH@n7IcoPC_38=!"
    b"o>})s49<(+oKWLO5e0)rZI*F~#}-OXtwwdKkz1^kaTNL(Tyqf4&#~K7AsAQpuDfzOhy~=vKDP`eTx6}G>m^q$vK34HUqAVm=l<#W"
    b"fBWYbTra=x(%R35&!%2|?e%o##l!uxb7#*EjD!qpvCs@U4HKk}?I(o&lXZ1&$WJ@$sboT;Za6Zhl3AK(#tsdM1RHSWPGN#00}bM>"
    b"-lT^Sk@2G_PL_M<i(kLs#qy?@RiPs}PJH28t<kS=x5jqN&6+o_79-Fr4U}NX?9z?g;ZJarJu+KkW*CwIP$OuMCV(#1<<Fckw-((9"
    b"q@bL8yh69UW6ZKJixztkrO)GzSu9j@MOYD4G)oB~z)!Bui<HI0FSiJ5=4n{a?R@Z!)A{RHJ0D)}Jlc9%7Ib8=jM4Iw8qbAsvU&(l"
    b"BE<|F(WA{tsAVzOHFtWhRAx?*W}pqGdSz~awqp`{vcq9L-|$ggV0bu*5Cv6cLTLX^iU!iYS4!j!N<$dFR4FkDVNEk?AS9q)aA+qw"
    b"!_==7KNgrs%N<1JWC$INSQW9ILD0miC%TTtJAU@RxXb7R`qd|OkKM4z)@;l)rG4$Ps_@dQSdXc69wlWaS9U#j;J|@Uhc%>Xuk3nD"
    b"sSUly3k{kk(>&iZ%hBzuWPa;v7P>(}FQT&IH7PX~T8EJ>f`jETNOY`UqY4?e8bF8es8LnPcBEicN{1J!-pEcbUv99qciO-NFJM*k"
    b"%9SH(*a&SX?ePD_REnXug=89cQLvlBT`qT`aIvzqvUHr?v>eRF6g`C@h8OEqm_nvV>U@Hssyd%sM+IAF>n274?tJo%)4um>9_I=p"
    b"T(L{7_VuqLv}AG<T@=Dx`C{Av*mO9>Vo}lfD(E(r&Vr`#H<h!>%!l!sN}<9v?JPAHD1g;sYpFWIEH9-KATT_hy9;=mkB^z)M-A_u"
    b"(QKfMk8bMu<HOIN7=B)k%7&ffNhZsw*-HZ4+MII<+SNI3fK?v4MAVK#ew>CfPy#n9EkDphLMLc-5A$nQDT{#Ul8LDN{7Us)h%Jgx"
    b"=^1(6#g};P$`j%f!;j{B1M<$m^GgHImmCYUl}etcIgtG;Fmb5mHORRzL=<oBBNf2**{53ew-EZ_8irp8V^sIQI{R<0&h2~sH4Fvb"
    b"Pq<cP<FISI5d|I4QrzSQ4Juu+(j6a)8J)0q@{7sMtX)bJdbpGTSqaJ74G^;1IEZ0nboFAkvvs-i*%xXIhR_DdZ{=~165^IH*<nxm"
    b"<+UP~@n4CyO3FIRVJb#R?49L+B>>?*Gt;OnEa1WN^yoayW1&a_0$zN>5mPSE^;X3S)tC~qnWOa;7{?g9t24^~+)@Kuc$4b|5>^q;"
    b"$hKzmOEz+`GH=;r**nl#v1fG4U#Zn_j%^28Ln=4o<H)dhm_LiLi6&_VH$I)uMWB3&&QIZNFhcr+Er)yb>t;IWi;>_wo#Z&t<**WW"
    b"&Jh$dUB57fhCXgKLO5jSTYDLEnOUVG6LVp_o~xU%s)rr2<#Z_@!u=~K`CK}EW*ivLk<pp4<N4ggzmB6Jk70iy#Dvtqz<{IKvJ+$n"
    b"KBQ!un@TNzfs8$b3V=PSwmrfhTq+LSZ{7!?Grt^~)zhd`x{r8RCu6VS+7*)W*)JW~V#&#sqAlE|r4+^&4nkSCqQYOpAv^N|k7I4L"
    b")=EVjedTbh-9n4%v*_7i8ll~kJEwY$r2`a&>>!jNTh{ti!d}^kg=7UFBJJ8?h_Cj#EO2QT5QasgKJ?&DO^FR^taTK8C^Fvc;P9Ns"
    b"q9j#$u=FTCATM*um!trVI+Gr+H!43v&zkCS7@pstGka67Yz`<4!7AdNvPfuBFi$~k5`tm^Y9r?Ijc`>{2OEO7dC@!OnPn79n=#QO"
    b"?CdgZabFlnPm4r|@@TzWZla4m57DZGK()nCByP$FA~nIlm{IOnhDs49n-XY1d75cOLlxLuvpXFY<+aHx0+m?fx8e*2&e+VAIYdTL"
    b"A{Z|syos>zR$HA7;LdT{%*%mg)xuuPV2E3@G@x-=L)At|TOPplqK#=}rHw15B^^RaQ`@#kmGL{??T;<t?nG!%FKRD|+^%A`tQDf}"
    b"u6vfgZ$(sdE&G%uf+3}H3f7}F^ro~%$%2w`pXN+mXn5RRr!WtX3;o8P*6+0M-Rt~iBS5-zcF;z^IF7|&tDB%GL=x!9r#CQ-l4uLI"
    b"?JqWLas86S)QezOW^B;zT{lBvTNt$1sDw&EgavG_6pQ49X#@sL$hsr?7t^;c5~s$opGd-EqwYz>i>P8Q74?#j<8io$=$VOFixx~X"
    b"<s}HCnE)`4s@ZvXD;hW-0rOCKb;LQ4&1Q$Yu-ERZ-&j|i6uTaYtp~Q?Y(VQiNh`+6&?GslF}(ejNStHUlU<TCt9taaU-QIW^5Cdy"
    b"{sm;nQHSeL1)_H7^a+NEBlU}!N)1yx7bNR0iSjVB52gUSFV4fLqi(-<tNs2aW?&5x>+<|{B3EjB<`m3vTPa=aCe?)>nRO9JX)dqo"
    b"^=T4Kud<9?z|ce9GZ7<Vw~NmeZi*qM_`wIm^EENK!%~{=muKonNT(ig35Dl0D}K}iHAQr!xoThk%5ei_+om&dGB-Xw<H<^BriaKE"
    b"+130rL1tuu+XI;?B*q6at?wFG?p1w;HCUWpB$DJ4sDy&R@PZhTw9hKd6Ty@$)M5}_T#EWgRgusk%Nd__zKn`vPA0J=!Y!Ru5@Gq5"
    b"6%xTzUzE41xQL6dY1m@3*Q%z9^Q@SR7urG&d4sl!%aum6l}|P|(uGM_Z8%wK*kB67n!Qe>eG&yKqO*7i;v+6a{&Osqhi$Z&rp<oz"
    b"Nz5gU+H+nsiu!idgq@Q{OrVl^PB*8rPGICD3Ve&>s|~9v4;Fvw)sj-nn0tE{gSLJ$5`u{6Fk2^r3@%v<;h%oMO8+n}lyr0%KpK=$"
    b")io6UET#^05b6Zoj427@f|9}LVoCz(LrJy<?8Vj$BVCS(bg(oe&w&Dn;Sr4H2iu7lKkT*z=?pL}Gd*_X(K)A?BZl)%VT%|*P{P8>"
    b"J3wzkzIm<v<zpOf`@!Yy`+q}E9kfXJ-PduRI<_(5tt|7}B`;|P4)&0{J2$_fU3=?2fQl%)y19LSi^1Lg%eB|f*5nIOzGTdS$ne?q"
    b"D-&VnSPBeLiPB(b0K1^b0-1I`4%w(}Yl2TxSHNWR!2$C+HgNK+QNjkCGDD6eB1Nn^JD=X{+<KHs%T1;gDDMCb{akr-vL432AmdlH"
    b"biD0taBs)Y-$agbsNLWT#@r>15nqx0wwpXrIHMGmP2a}q4POqE2#4~bFkf!UR<?VQhpETW)t93NXB%KxT008M6Hsha$gDJ2r=(#@"
    b"SyDhz);rFQwqm{Ztego%dZrOXpAmQnoI&t`QN7~P&FoRiWjX@O7Y<D6(LDzgB{kv#QLWq3#6Os*6+=9uaNyUPD-Fu@l4nkt`T13m"
    b"R2Aktts9C8H8En4*0e>hAt$A>i%lse^G02!h3Px_HQb2vddj}jxxrx4o>{`|+j+lHDX-Fa1(K2t*fPv;KKIG7u*``S@<+%AS+b#&"
    b"B|n#yRr4rGO>QJ4<ptL6j`T{)p|xC7sW_W@J%!O`V{fmd8`6-B%PDrIg`@4vlx6bVOQNT1p7Yk|<eBjtypub!=B2DRC^#wnss#u+"
    b"8WTE=h22X#vtbrA9_I!j2TAq9Cg$uCy|iMjlWLz>dG8FHSW8*1xY!;=na6B9TrcZ03NaQMW^K)q=txQ0XxmIBSTKm(fS*Mz=QF2{"
    b"j>2*_i6J*W<6IJrqx?L#hKt!rSplW23qL_8b!uQ8PCHUgJkbdhv*%!!36SjBS2iDW!j&C?mq0v;GGhY?;#kG6mWB;1{X7Ck<<whr"
    b"-U%z<5d$g=ycWKqL9W>_r^S4ZNc0!(J$3`2Xj2+p@xe?jLxja>ku4E+Mn*;g%Qc}@r*#HH4Hhb048F*fE9?X7pZLJcf-i-$N*@4r"
    b"WB{J-muS}b1c*;mDx%SFf<#K9D7%e|&8j4s^)Ym`Kfm3+_icD5r^51fdEsZV5{$XBQ%c9*)pe7`M5?b4=<SdBC7{#3x7qpN*6`U{"
    b"&zFIJhv~D7iH^>p_2bCbUGL?(osXI1Lnkd9pdR-Dqh@ukZaG2ZE)>T_x*yUUNJ*$eBs|AOsuvlC9G+|hWqS(K+WGXd!>*X|=q!v4"
    b"?|jzz{tFJQZ+Evvgr3k#fG#ja%sWa(xYQgO%4V~BWuh5(r7pXM@^X}&m-iz&L9fMH(ta!V3||;)LkiO^(k#(sPaebpjI?FDg;ef@"
    b"W+)t&r8aZG=nf#bR1!f<a_?4I#sI5B9|cb>&|x}H2X@LBDWx!vPg%}*I2y8bjp=3e0K}Ss2OvG*)pYn|wS_BER0Pwrk7)`l?_=z1"
    b"SzCbLK+;U5_R7<cUE;-i5{f%yURI>!&^rM$*%D=#)u_?UN`rsQbC~u9xd_j%YX=6qI5q;jByNpAn4e<Uf#qtY#ba{k_;1wUzr~$+"
    b"CBF$^lPqqD)!&Ua8C&<ldbYydk|TtU>V6eg0!aKd78Td%054#5xRWbK)QIiKftX4*hr9V!O%Gwls18J;D{25=C~CMnhV?EP?rVX6"
    b"BX?G_#T!!MnC+Ltn8AZ{Fo;eZ`iri~ogH4RpZ6P<rg;Oh*w*rwmaAwzCzey{#TWYKE5K}Pbq99cLN&j-RN}vy{=0olnBTeiuygZq"
    b"`}&r%{oUQ|d+U7z@qhYWc(JdKqmaW4Ksx0{eaWdeVR~1c3yXfkcSHw9oc^H$*}?4o0r+ch0CsWsYq0;Y0QG{UuIMt>&9d74Y>Vg3"
    b";fI$ZVB}F?dSXB{e|rNZzxc#(mN1#!UUjE6&x$F~M(nUg7$i9mJFXTz)?T%+G+!zVJ5tD|JYS_01VScJFKQtx@$+H|S)%Ys%q)bW"
    b"avYW4zl$CPdCU<6*fN5nc~OO}&a=7GlTPQqAGg1}OAa}oec0X#FX0@w{hQ79XB*ppeuVEnx$CsQzuf+QU8LPabC-|4kljpROM{)b"
    b"L_4$^I-EIIpxBQ(U;LMJJ@|tukMI{$ERs&1^uwCYH#IeVbbQ)5@(z}GV|wb$DgJx(<Wc-*Y8wB}jS~c>dDJ2Nuc?WX_;qsp7?qly"
    b"c;omCYx?9kRiC2oqdDruL~dr{Bz8N163QKL+{}x?@|<GiN`P6MXU~ZkQKa)bhw8onH~VzaYtECyZAd}Y!a!zj(3+(rc~DabkJCV3"
    b"z^5kxD0>lBi>TLg)H9W!!VZSP=He+^17iBb#|R0AQ~X<oQ@k!JboGk2rBaIYiZ@aM@SNgFLmNoN6Gb?X%6svk6rc6TSc0i8K;l9h"
    b"7!}ZDV~iAzrW+3#fiP`k$r4FGidcam0#+UO*dZVnXPoJ9J&Sj~KFA=lYL{#Y6vHB=_d!I%rmn=tGYE@zi)f&h>=M&JExh+32NK5|"
    b"NEn?U?5}4?|590-xNa$CP<LG6h@~BrB>d67dJN9cEXB{uNy-hTo&8D54W(rpG!s9(qV7`7$Ct>d+Bl_J9joKlYw!Nm8oXV*SqqJp"
    b"c8>3{#lH_1>@Jq{Pli&-0+hn-a%gCoFY;=$4+x(eNOeMz+n=x2i|3dIsi`q6Lp5G0OOPXU!rItu-q3O7Bb=kVX^4_(iF(lG^m2_A"
    b"si=weK8l<HTNXTv<}c&pg<OO>NhXoSLX&y-bTQtGwg!=Pr8XsU?0UB9j_u~gGD>=|I@YC)JvBatdfm*9qYaF0h>Nz?mB-PG(XM^`"
    b"QMS8O6VJbq7Px4XW;e98Uu)S$sm!|U?<0$RoK;byCOxWqUH6dCy{-|A;K&xQu|hn}&nJ{>eu&^ny5JXDkC=g!qHFCcND?0O*#(3p"
    b"ERsd*!7mmt63uYr0g%-T0<pU+l8=*eQn80dN}eaHtI@1bGAE2+V?}#%aFslJG*&cVN>>~3x8)OohQIrEw@~PoILTo3D{AXqwkWzs"
    b"m(L-QI4ss@+_iJ$w8Zpu&#uYko(8y#>+P<ttdid5#51UPE`(IdmIrLJfen-9?!zWy#8^z$DBjG#0a*exoD*5$U2E)LQBn)wtraqw"
    b"t%qwqOfwgzi(09%A?;OcqMp1Ab~e^KpWU^483;Q9(qATaHfR(s@cW5op;l?Z@f#nxBaUtQJZtVflu|gTuBPC;oX{dNEAA$S8gqpz"
    b")w5ez$83jI^A#Dl7YdD9cv4NZ|MUpW;J0q_SYqVV@YUna)@6qynbgPh4Xr9zVT|YW?Y;K<8&2oXUv++QEfUR^?Oq;;W!c!|u;nT`"
    b"kaaijSIqqF)`#4~f_ZE3-ba`nt5nA0Om=Q<$T29<;{!<U{(Ae%yBOiB^T8D|E$2oohTBF&Q{8+Hy4SLmu}Y8(o83GYqR3WQi^4(x"
    b"4glO2SOq&j@FUnVz%Mj>aWaE-OzZ?Hj?=p>l$den&dVk~`KkS|9PyZo1h2&zS1^v)^bm>GT%0(XY(4f&$i~8rC1Qo{iDvmCk66zE"
    b"FKvJE2w4C*Bk3$P3CUSjKX>9Xl^?p=!%_?Pof>Yz@=OMlCF$lY^GzI2n)PsE^1V^AjcE0-9K8&07nB{w{?Ig#_9(m&QFnG3WX__{"
    b"=34A|IEUIa^?#QU=h)3DkG7pS(p+3*xPWgy^#E~9UU`BDaSXtdgotAhb{Qj%%Uin*5~mJ7CQ4kS?oR~WqCjzmw>^({MPc=oAZA({"
    b"LT%H`S1=t6ph+~ybVRNe%|E7Z)MSF-HFC#=_MsNWlD2AM<vQK0_S}S<av<YLqj+t^k`O8WzETgvCwH~WeQ882J_Uk>YMy#1KD(y0"
    b"2PJdF=BN!nVIaRKh5s`c&rhePxh_N&8}N?@zmvQ)<xw^3D~+Nr;@SniWy<IxG^*GqsWyhd(fc?Y>G&TRexZlZe%c6=hWE1=E=W=S"
    b"6rg&<ooM`$Z<Q?;)xtjl0Y(P`R5--m#sgG@nx`K7Po3u;0{<nDH5-1Zi>R6G{w_%n!JaPtk|C{I)In8zdM3jTYDbU1pTL9N{F@Bg"
    b"HDc_=(5Ersf?%I3?LY8RHftqXCDfsr`Hw^<4hBZ&*Q`MLqL1PtXoF~i6ti6-6Yho;MTH*R9V(MA^&Slf5|D4a)}I$P7i{m*5JRO!"
    b"!$<Xoq*$;h*Moa|P5%%df^C;ddHtqVI>E;2ES^wx(nVJ%;mf8Bic#~(=+o{ay)IO1L=fq6pYY6udWk-si2Frxvl05!OGvb=H0#Zo"
    b"-IrX!B(p^q2Ifq<b6l>>WLeF;-XwtpTBq(STHW+_>mDB5fj%7{@y?z1I$Iypoy_jM!<qQUQUA&H_8;y>xPYsY8~JYk01{h>Lj4ZC"
    b"i&XamJ4YvsAsc4}^W(;mO>6-ccX#;x6=;!e46lCGxq>d-Uv+Lhb|n9H<?8H{>z(z@_MK}^7)lj~!dy(O9^aOZYXNY(=u%7*t6sz5"
    b"CbjGOv7+MIPVHTT<0_S6W8^BFTML03$+D9$+FgXo{Xth#PvLU+b~V}Vo$=aX=YK!y-1)eNfMwE}v8|WA3hLX{g!9>r?W>+{qC@<e"
    b"%ODK%yEn_Ad-MX^qTNjpgV@Dyh9{1*K7QgD#m}PA@Ut4RINDOUm%zo*`&m!%i=P#P=>M_7jQ@WcsF;N+>*nq7qZt<l<}%5w3ZspO"
    b"jMGap>o&VVP>OZS9V6s<7Q393u-)0Dvm=)&zIf~$JwjQPH{RR+?yl3mw*kMBnXUC^vgReSIJ4Labul!y1-7$q+H_>5@!2nwdJ1b5"
    b"2PmPTvvpueGzh!ZB1CHvgdG`+szr8RJ?Ivq;WBb`juk3ZzhtTzy2XnNS}zCq4g$u}vZR=CJHHJBi*<<~7pXi*qIIw>@9q)GRZGAh"
    b"Eljy!TU)vv;KN>y5zpu;XBQ#B`;v1{)qpaL^zJe%;50u8r1`<v!^7jQm}+u{x~stB2^HTxhSNq0YQOhU=eG|#pI_^Nj-J&p=oCIQ"
    b"2<jaM^!_`E<{h)4Xd#1xm1_q3P7*L!zcc7D1bEQ;j~53#8CD`Ag8z>S2Oc%OQ9;6`=~W_yM@BnN8bRE%+G-_@CvH$}4?)Ef1Qg$G"
    b"F!3KTka)L6@WY1`mq_OaiYsoViaiM~{uBd?OK93fbn!h1D;|FY>lRyFy<AjIQ+o7od*p9x*l$Y;PFzHYaPnG)WfUSm;sl^MjElNy"
    b"$FvFC-Dz>R!H=KO3u(zo_lcsGr@9;#Eo39rc(TCcdw$T2wma-{!2A(Hd`AS;=0qCA*0vDoLqt>i!FN3WWf*-Mon<<=9(Vq-ff}av"
    b"y{|iWE{8O290OtvnW6)Ao7Pf#w4zAMzC_Mhp{uhX;5}AK#)kUdrRRMQi#)OO{WOPZU7OvgI!Rz>)jEhA5CgLy(RlKEHO-8#8<*xD"
    b"z+vvSz|}c$ZAQo5kXs{3cjeYkmA0)Wmc7yRKO)*cgO<q8$a)VVY-}2Pc@GQU8ls=dliG#TnvcJ2rXE)M)F_fhiU2Z&A`Udx4w)6K"
    b"EY#`^Uyj)i!oYGXCT#z+5{myvhyX82KfTbz0|QRyle^oG?xDVP`w>VKAKl)0?{53czwLbVh&b){pF)B5`hRvdAM-0Wj3Y`h7U)LH"
    b"J6l5_8&`(87~-_=J|YHvWh3p3O^@RN^VIaz*!a;ia6D}P=3A<8*g+86-`#D0zfL;cyN@tW$!~5G<G-@mx%XAz?rvf4)?mm|XyY*4"
    b"u?TYPq*z}l@bKgei$i>Ldg_!E&KTZO)a0?L6DKC<&D&GcZ>IhcjyQQZ;+O!Q)|kX1lueV^fWDG2t^l1JM-qm|3A#<-^k6aqoN*7t"
    b"ipSbp?P;dYBw3nB$G`P)=NG?<HF!7r_v|Y7EsnWMEm}$#+m$Zo1sTvkMk2M9TFdYkC0|j1LyCNa*TYS3gwZ`fiLmHlU9f7EtUG>$"
    b"pD7+%nN}Iw^DlZ)Zmc8~kbnS9mwa-N&%Tr*M_2|U+L5(UsK723^v4DH`n%3&pQ8nW%;eqipN@~60Umv1a%$|&bjYf`_D46))<EXo"
    b"e(-=<4hIa`ax-|g778#F<^I+~o;Nu%EK#%vebf-jsT_*cOF&pona)C}cYx`d9X^nqTgzmi8^TbY<40FRBumZr<7d*fos^id1Lbd%"
    b"CQ$d|xI{#{MtkesM_z9ltQe72mQ@*d#X#bYU{}8PjOQYjvftUT7bu+mj&tCdb(TTI?(2IF^Dyq+AAmR8{`yAe7GQ7lO8eLAo!{M?"
    b"+w(@)@nGV}36Qc+6lyT54fpg3*z(^dLWnvY^l%seS%$%yskExTo0>S{U}HenP_JbP;}3F#`_lew+Ic0LwH_>rh2o-bQLy+Im+K9#"
    b"6tD(C<ORfm)mlbB&9XBY6uq?8rC`$s!3hrj%H}Dzi-A!|_#}mhc2+S8lA8lYQ#lW-D;rl3|3)cL2`-c80z#e_)k5582V5T;a-%*2"
    b"MvLbtFBbmrOZJQqD6|5cMxiRpqEy!`xw4!mRRSIL?5%R<lgAWHAm>8+Q|#9y`yjRA#nu!=#oESSUY81sm6ERy&m@d`feyH*!VlQ9"
    b"8GNnv%7RWp7xPS*zz`Dh6kCqOfyQS7o_M4sFS1+^a40Hh5tWUIHzdO`f(~&?(RjeSf%|>AQCRZd@as!HaBHcDMKm`#ebjHBgMCHN"
    b"Po{7l<O^KWVGWZO-)*os!R&o;S?ex-bD<2to%G8sB_gRlQdzUnqzK8XQU+e2(^4vTW^8OcmrD&tIbI7E#2`hL!Xs#gw3DtETL#W="
    b"=+V@489Ym29+0C|uY=UkaQlx>ofz+r5xN$t_4z{889OsQJ$`Z~KXxWJGj$?=^ho~H=*)4OUeaFD-0Sjb#B6@K&{`zlfm$iQv|MkZ"
    b"SdY?_Wv4Aw;N($Q6;*=T=t>}dGtd9Qp;t0l_-}Cd#Hp!VKKItN;~w?Pg_UZ{VkN;=?mUH>LLhRa6*|$eKr3?dv2rR~n~O$l6+4GC"
    b"WooNfl+?6Y7@e74bdPM1zR%WR6K((L5u6H~&b_~}G_e0A9}~78UT%MRxAWO`XZw2!bJ*Uvj#h^N49)vK-=x#S*7fcCmm>omM!Bmh"
    b"@o|Z>#;H23{1s*@Sn+(@FDkwnlA4+emUi}=vK^-FMWGF#(~5p^!=)E_AZ!TXAR}Vy30}hE;8Zc}med{QT!TkXLkr$Teo#)nF+#~K"
    b"G%<&giE7D79Z3yS)ASpocBX=x9W%zCW@VP5co_g7tGyQ;ObvG#L0E51zJR@Rr*rEvzfR(3-JM@-;W^=>M|c6<xw5%^Z@shiUT5<$"
    b"UBuqM()s#Vc*ea0A8&pHGI0CzTkz{|P|Rt6^yT*bYdort<=)l2cG`acgvw>u&?@}AlF8$8H)b|pDd+LZ?YvLsFP;)`GrodK6q?3g"
    b"B89*p(mu1ci?4=XhJxmG3!`p%QN{&tk_c80_ZCC2_(JUP_8z0Xt*clP@_hxrcF&8Da4{gTSx%pG<c53^FB2;@%+`cKUVzfGo~M-$"
    b"=yoo045Emk-;3ZSmF8P4{+IO{u!p&dyF;_lQQQ<PqerDQeY!JsuYK!QG$v|GVzQ3FFACs6hhm5avssc5j+BrDIw6XgBDxyi1L_@N"
    b"88n%z9g!9JzaedhRD>RwQq@Gq1l;lHV7j8^hGGL?EilHN?uA#&)!DMZ-f3loA*>x6#!#f&b6FQ{^RexDU$-C6Pyv~DyOh!-vt$bK"
    b"zzCq1QSj4W7y)CYRcFQ**6L9zdyW9MghF9oFVRJ^5ATUBu{qR(w5@aezCJP!C4G;)N|mcy>m*G>sZ|k4DCM-)I7D=0g_2B5Voj_a"
    b"l!#8T9TbVLnY8Osb)&`rlNi~1_(oY{Di{3{&!)KF&~Yj0!;h<D0|1f5Z37yj(F`dAvQ!geIp{g25@Nnp%cIXQTG{gmHy0LxFIrPo"
    b"su{PPm*te(nBP**xy_S5E>&s+iyY8U)}9WMOrbE~R;?w)fD4C(fp}ocVrk~3B;L-YOO7QGrC)p{`||$7&LuIvHD}F|{5zs{F}wfJ"
    b"(EMSjlG1vx&>&q^k}e!NP&iO{dAD77rF^h>uw?7PJoDX7(uD)1LdhT6Z5M_P9n8)jvSY#bYf1ZXu=FwxWS4z-rQpAuwe_J+Zu$v3"
    b"Q9dxAeQ9vFoe&`p%}y+@G?uGLJ5f0B@}c=%W8$Fy(n|#^LA3lrHDMQCI#@h3pWSU2245~@4<1mvpfVl=y9gozGPe+@o9aBgvi<1Z"
    b"&Zjr@8v#*43$_(3cRk=YmS@>D6!_uAsjUG_P-BCSi`k1ANnin?wncBP?a-H)rpzi_b(^oZ7TLZix5P771Ue#Hn+gDH(~L%~jguv#"
    b"F;~o*)Qc)_ZG^2xTO(XX(p&jIzxb=Oeec`O)h$~~yppvkBzG%W6waG;xAk7<cVAoQ3Q9-J6!5k<s^HcR#(;kNy|@T<j~()CZStDE"
    b"&JuGG(3{)5!F}GX_!H*NMy=mE#{62UuS5|)j&gdX#!U_*M;Zc%9c*+DK!P!wzHe)a1qm_>KeiPHSw%0o&sMHvE{g&CjN<j1UUZz^"
    b"+AxfkHc$^0M6>c()B1SQN}tn8&*s#VHoUbW8RZ1eR+0o%kYHPjrhFO>s;9NbQ>81+>+{X+KR>b|&5W%W%_G^DQl&{jtrPBYJc+!#"
    b"%Y|}bIa?mocG0jQ9=V07`$%6FumoH2z^g*5z_?)yd9!wOESLk1S=zg*9JU*gQNh}bRyJY>FS0Du>TTpgojyiv%GN6Ay+%P>3-i%?"
    b"Y;;Zf9#L7{EbTCuH-=I&dMmVo5K#c354>E=4j0!6UM6by>e@J#irI$Zn&xGqNhlt96oev%sA5Mgyk%myl~@QtG0(cQ#8!syk-JQ6"
    b"MOMVV>BLq<vNfaiab_P|6TU~(<UBlnim^xpe~zn2w<J(V=LC}0K{HtvJi_axf*Dl1OL^Ojt5t+1WblCJ^a47L8)z-G8a`$k80@L*"
    b"Ce6i{w~|_X6?oNC`I28vhRSSDV68+KUj-@6c?w;zbJs33h8(pw(y?s--Ed^%z1=9(!g9Ne-_B>dRI;$vcx7q`Bv5hoMHzXZ3`q&D"
    b"TyEsS1CnMk86$n4Y8oOdT?Y@wmz9Hho6;lKeg;w5p@5|1%sL0GDo(B$WeZc*Yd%*j77usn{AjhZP(zDsbR(e$v~|MZN&N9GW*+4w"
    b"#kAgtgmPI|uTG7mS=VG;bS>bXH97tpdm5%D(}xGWhjwf15M}7f>2vh0L|EHeC8@&~4xbrZNmNBqD4Ho-DV;KG>hFM9q(g?H|F#lG"
    b"%07+|`(Y>IT<uPydy?HaQ!+Nw>Dy4W2OZ}m3sXPr)ao_gpi&7cUX&iKufX$|O)x;QiCNC!*KWhrfO~doGssyY3!|Sj$1u5(=%ML_"
    b"0?n~%olZygOet6p{yI{iT-I>%0gU<R5{C3n57S5xwrX7P9wYyHD}K1|eJM`w!JJVGRa!YS^?H>br@fe>q2D>iJ^0O*v-80>Xfg(j"
    b"GZkCUet;04vCGW}OpetXz$lDONK{QD=bEW66S7#@D5heei)Iu>AZ^34YPz$7XzcUS{_LCumv#=PKuSA<p3Q1kD{j3X6^4Y37Hrb_"
    b"@*(1i{LwxAroWowrUXbb@R&b#$Yc7OXc#0}pD(l`1a4;T3FS;PAaSwGGiw2*N_WJvw#hV~2&I#>daz6zN5!;${7c)x36UagJF=yn"
    b"c#W4Gq@n#v>xZ1Qa&k!<N9+KuU2i5#eRSmp8Vr-a*oeb!?c<{p>e?*<){@FtQ*f&#t?j=xG5+@WbpNm&MR=l(Y|(a#O;$Km112bp"
    b"XWV2ZOY8<AK}n&aPf#?xnXngDgQ^60&7Ge7pN3TF4k8I&1ASqF!m`S+w`mxgo;WoVH52Mxf@QUEUjS)`<?N8Mcd9mQK|0Za!C_}t"
    b"hWMI|T3~$>?vL!1%UV|&Z-TJeLQ-{EnY5F8w<^bNu-O~xeL|wuq6FCh8!;gg!DchjHBgIQk25IQtV-Lubo(U>-nay1$Z)&C94nPU"
    b"+F=>h_5foNOzvZCjyH(E_hXM%?-=*d{Zaa*#ltr{7r4v*IB3&jV`-L>hE{p+ySW#nXGyuzTgQY?hUitllFp^y-X%5Vi`grC4wpUa"
    b"7z5w6Z}UcK7*+Sa$NiJCszr27&bwyzitF|FxL0P9s)){6vRTQ7<CSKf=LQ$HwUiu_BpVTaODAGG-IF>7Glf}+o=0DrhfT(XugYLj"
    b"&<WmpD$Rmuc~8a+Vp~(Qc3E0fqIrd=!ssT#ahXu|6!60*4I`wb9kM|V*schTEE?om7kv3dxWcx83<XyTlig^65P18lH+K*hnDXg_"
    b"33n1D*;(`pCDKGv>BT?;d7R!;;y4DvmiC8tM}(|pure(Qe?u#V0Vj9Ga%ya9GJlD8a-TD(dl!bN3^AeS?M2tD@t>ZWnx4tej2@XB"
    b"Pub>=O<d5sv}2hhUKBk((tyh}<^z_pTs3@@#sr}SH{eRBFN7x{)Ms(hMr^^ubXQnO?~GplWQD<OT$};tQV3qMsh~7OqBQ+0Ipvkh"
    b"70i7&Bt_K#vSqnfFDZ&RQfpOMG^mP}n~Cv1PAQ=)+J(gmG|HOB7%v>O7HlFI$EC2R80edIP7mA7yKK7dAsfeY$AwC3k*mMp$l@~O"
    b"rdcxvlVD$Ew=>RN3XO$e7V&Vz=MN)J5`oBJ1n29BLdh#tb4rKr6l0)Rueq}C>O>e6#VD*qa%f+>-2THa9mAH1m!+9e*L09&A_z12"
    b"(GBMkg)&dCp<UdI4h2$&r_Lu2JD+_RIJBOvsrVL+iwqy@!rpA>gKsd(8jtTPyaP8VUhCI4@HHmoeg7`hg8Gyi<gd3ocdoEtJD**V"
    b"y=b*2DT&OrYnb~}1OdMHb?53W$`0|X8&2oumCn{pG$;%@p0c?K70v?<FzcidLKe`7Y^JKT;ckC_4gT?9N0BFKltKZj$+-BkjszVd"
    b"i2GN*|FHewA^eSMU>!V8zY3mdP@=%gwa2s@O->Npm77<P(4dyY1Cs0w#C6cTMgC+cy)mAPC^#bH*t#R8%D@6rQI%yp+N-l7Q2-Q7"
    b"*#V^b%s1vqF_4!mu_KjeCy}`#yF@$UYd6eO!<n`S5Bm^9Ott^?$m!f!=K*{q;*QT#)0-?x8SYFe!_@>FQ||DF6Xhn0mq{<!WSA)2"
    b"CHCp(`PKr|+1&dLj);!=6q!+Sgx0(OWyTohZ)2gUFw7(7wqg@W(0DwtL~i~%`eH<nAPbZ!!s<67FbO0OT60F~P4e)`QMrzBe-NJ)"
    b"Sy0RE+H_tWak35*Bf|$4DUc6mmup2Z&d1@j(FF9C#0mW}LjfF<9nsd8Jk%CnszJIU9+tfG*SqaM;P!D7I!XQ7xZA#Wqy2^Oqwm~Q"
    b"$m90M?W<pP%S$bp2e1%%HWo-&f6d|Y?BwY58{_%uskiep$EU}0$EPNbIxIVC(|LhSidJ@Pd~z}@tOXus&2qQ>C~-&<gls`huuRu{"
    b"e5OLP;V)NLRavU{<b{HK%-k-52QXm;7qAeCw!eLdqD>g`l{19S_cuD<Z$6C-hI$Pn!=a8=hMOMJ9!joBa41>QgK)KQPFup(N7^Uh"
    b";I?dg&B_Od6&tW%C!&wG`!gmFXliT>PsbTu!_PEV=G{hW_TNSa{<Sdhv+Tg3d}d&7AFjK6N;yICFsZ3bKIKX0J5`u0F<D3qsNT$w"
    b"sSjl^Ix?CY&mWzb#wdE1f?lizH$(4Mje}-@v$T^(LOlk<Ia(>;O(T5Cfi#3~P6C+3^hyp>oW+nNYN0K86cHe>-KOKdfZg^EAI3vL"
    b"_^x%a1@A_y)!>zv>OyZUrbIB_MA<cYHGyQh<Hy5^1jm~loU_C<m533Jb}7QWih7AEmC{fcLye>oMKBaSt2B`g-2kX(k5352Sr%`p"
    b"q&cl(dDWL;qX`NEy<WgTlC@$Tg`kntN~=6@aG+U1omI`hP_5MbkrbSL5`<c}r%mZ)&nl-npRH4p0d}BbM<0q#{mDaH{8KGxB;{IJ"
    b"vxGhE%F}h$z_SZP=}DyZZ37dq9|f!wNjbWbH9(kJ0?tm;exWo~tFBsZSB<hp{Be%;@T}bV;8th-TRax)0wtMI2H>SgiKj)FJH}Q5"
    b"pq<;7+kaU{AXpazr~<e<nEEm+^b)GtLBKTC2|?5gL!)5UIZ-basywW=^u}Igbfr}vqtI2FNta$|+Q%5<F@-R4<<iR1(Uk@h4YT%Q"
    b"Z&7w_+edaZ)U9~9b%J609Ku`-HS96rEXB{*xR_eFD1Inn6q_36$2KkW6H43gjZOpVmq3Dr&*3pa3n&#V9w-z(Xr+)?;5*Tb(FO;v"
    b"f2jd|<L!ebS`}{X@EZTo<5&@AWD&C9htb)9i&JmItyL>0I4YJ3xT_UbfLrC+UY0H6uq;;;Y6u~6!7Mey>_Wj7am!*+66eyT#vaw<"
    b"KIZ3FD%Db6CZ(k?=o>xLa?k4)6+CO9qTlD215|64(bimFoZ_FCBs!SWHbpc%73V?x?FPL_J2pi>>yXg!qZ=7Y0}a@tuy!7E-IKzX"
    b"%F#Q|yv5P=nrezj>TQ2W=$L#irPXjR^{1VFp6ilT2$oO(oVVsVLAuDWAnQAPJS-~~!%4Emd^N(ta5iAD1~pb0*D9IEbsMqNm))+Z"
    b"a1kO4R1{LLHFy>eiN!TDLE#Z|=QB?f7>TFB(%&$W2^d63U@+~x%o4*rud`1aMvsinj2+MCCjNCiEx-_Ol1xbrK@P<xqH;EdsMQjz"
    b"6Lw*N&B{d1dXg4h^wcY{<-#heuJHT=@)@HDYS$2wc}ZKOY6fB-gJC3T<-;Z3ITv*>3aDsSu+q8A1rYRnmxI?tM{D%?Kw{#MRQ5O5"
    b"XNl$Ar1D(OK>>b@-dRG9vceP^_LPYEczPzNkr}U*A}g^>sU$dAhZA;QTypSku=;ueNu3NSe<{tbHIlowr$<C-*Gh#VhajB9)yV6?"
    b"ys0rb8>X9KQlrDds`8eG(`$HX!#Nl(lm0oTxagW&6NW67;%g)7LW>x7Bx}(2vxJ8gDb~IaX76v%^-z!q%FN~1ok#I%BfPS72`dYE"
    b"Po~y4iq1-0bxtHC4VzZ`%QkHdeWKfXuBWcsMb`}>em{v+3rRZ$XEPc|Di?_&dqy#;6cgNEB^q{L+dVxfCm()s#~dp{Dw3ecvBI>I"
    b"qcmKV7b>GxYef$}^89EqVz(Y9dc>=Zy+oy6uoh+(MUw?J%Cc=@BJwYEIT}S~1Bgx+V3(auBm7_?4M(bm<jD=r4QQibY~8`<9y09o"
    b"u0cwyMY872rCL$TLR%UvmJBMjgR4bS_=rnxmhd=CqbtGo;uSW=df~?`6QxScNW!Ml%=lZnvZOatWmf@WO((+Y!d8}z$;(bK*&t^M"
    b"^ST9i<alG22X3R3yC`;Gy(#4a-A;Ud;Dq`(y8xK@woSW|CS4Pz+Lb%f<+e?vPz!RiO2k7FhY}!BJ*|)|>_y4K)-_2hYZ<k0ZuG)W"
    b"TPQgEnjm{MYa#jWgt?CY<3q9Vw!gdHx&KgJcoH}-8T~|(dD@=4UL&*!iBr>7UKZL)nD0B6+jp+11EK3MQXb=V*c~9#KmIkAM%96?"
    b"S-RmRxl?#j;{bsRo^Hx=D|ktzT5%n?AzugLYG8v`hm3;`sH<P1F4QIT8>9BRE6RJ3Q+ktCOnHUUeXv87d}_<#0oi*tXF;_-3n@0_"
    b"P&&qSYabCaML!sns%Z2$Szmao;$QF^T>Y-<)S*mZHf6eXNRdf&;APUo+U^Xemi=0AXUKW-u}Z_AuQW;+Z&2*t>svb?+#;T(6$mc*"
    b"jvYN>T=E&FKh%-<gF&*CCiQAb2wh!D+CQVoCmGfz3-X*iFJmtmEeqvxzJ_O@6tm*MOR!tlQhi-hUPg{dpv98$WOs?)^t2>&^+Uvf"
    b"=|%zqq18ZvIwBGpVpiPGA97g4&o;MkckgD861f3ecVsySWhys5IX*Vyj2=6dKY7AAHa&I1$>s7VMst|2*24TrSBMbG7`O-cmpz>v"
    b"YD27BS}>bz&ix{{RGF2X(|2*wd6tvpbsa=(xD!hnpE5Ha?<KrC=_K=u@Uq@m1#q)Km1AtV`K37l(sA2&Zev#DKYj?!u(?_@LRQ)$"
    b"uyYLY>HUemT6;1sla|x^x7!cCBQbndbZ5?CeS~!-EvN_qI6gB`vbIx^4N2(YCT0#Bua{DtZ7Dz>hU^ym8_EsB?Y7C|AzBn*HbYUe"
    b"%4M13;K0<dCf%?HFAQ7i?vdQ34!ObbFA*A$B!L^10FqubobFK^wb+tL4qZ<WUh;{;OiBr(j0GE^2$j>`VOmooH(jMUy;7^udbE&("
    b"jiaP?KD>tZ%#UusDdFq(=eH<xR-|!lCKI0w`iIHR7ZHUlHcMX=jK9nLcmK$1*Hd1*go)`yy5qolSWkqWk@<Oq7nAI&D14bDf-;n8"
    b"00y;QY6WY?2|ZTu#gwOf4<fo@xF2`$<+L;SvZogiXUJCORJ~F|AFt!UNyhj+omN<4VPlh1x$*pwnUne4%sZ3g_8uCsky!4aVJTA{"
    b"p=^GY>+pnCd{l5JBeWEtiVvTgGhqBG_?n@hNx4c1PHxbVr~piIa#5~l)PiA%a9m<nMq7vBKCAm8<w0V8kcy>7tjpc7^@>yX+#4B@"
    b"nu^%6?1Sp6sEHN@@p#LeXXjM^L|f3p0v*#Zo*dq+sSYVt%fL9#KM9&*HZ0{>wa|{d($IaB%EYcUp}5xTn6XZNLa|OFvOSXZqfS2I"
    b"7ke0$UP7LjuKO$sqzI(PvQ+h(#Dv^kxbfSnxI@`&){9p>Unn$cA}thhL((xT9y_5MPv{bLbG>utJ*V>@ACkY#hU8X(`X8Q+6OXd`"
    b"aW~RXmAi%aa8(d{FTjD)C9p!y;pB<%ZT1KPp(%?pc?sNXRYNXu=OTR2o5n0Aoqm!5pT#K;BkJw#%<FPf0(9=4CU_9`xRibx*?8TP"
    b"I;t@zkJXDSO{qW0Bsu6o5(&=cp`%Z9kYENL;8**>BbEvmmAOZc&^-b_1&fmH>wywVb&s7or@7JS9<PdX%*cpV*(A_Ny`6F^ok$~@"
    b"TtCuH4X8+eJl?*cK;APMK+e#!w^BeD$Ut=+jfr9)jLcO1MWba2+iBHvcs&IHFq0Fhs8_=^JSFV23ykrLe(|ZHzn3@?$?zt1T0@+k"
    b"<zUYvGQ~$;5xW%np+^LbGLu03z<rE$YZP3Qr2@iVS2j9ZH%UWs>yhM3!XquT@2|JNyu1BiD`cNm|HQ8Th{>3!)x(e@opPI^9k+$o"
    b"Nx_xKi>3YGGVB75uu}QTai!#|S8t=Gick<eR5YAKjd6+3do$?ULl@Iz4(Fz$zs1AfG`hICK~qd}(BGN=DNRtOvQVoxY<C@&JN{%="
    b"mc3fAhY}f6U#h+lPp<ytU;_^at)g~*rxRe}9VGF=jtUE{s2(h<pMB}q6IAo@OQY^KR?B$BC>6(aR^%xxIpw5~Y~`7Ui+`*<Ysii#"
    b"yaA9)Hhh}d3CxkuSXtJt+x4T4T=PPq(%Q|jlIDpgr=Z{r+SP+21@4GCTy99$Zk^Az$ZYcW>tbIDNrA`p@SYU$Pn#j^THEu48lPV0"
    b"3RU5WH2_aMNeL#(Y9}9);9l1q#AT+(Z0GE!908a5Q=lMIwrH%<b<*BNpA6)-h@g`;xh^tPZ)|iz++=u6M8CxX;-Z37Scr%a4ql{)"
    b"X^R@XYg5<G&1>y1ACrvDL-hck|L?~rPFteN^g-wIq%zLu>ExDY3E=bm*v8ih_OQ^*7fR^lCi`=&HbJBTp2iJcVb{bxP%>e1u}Gn@"
    b"a6TvyT#vY^V=GN4!l@Y3n2_Zd{OhJp6sij=HRp|bYq3&<(F|r408|KTm|)qhOKxm>YI5?(=rp@^$sHdbpJ8Q5vpsPHov%+6YJf;V"
    b"+reNE8aIIR{y+SP8J7"
)


def load_embedded_ib_module():
    """내장 IB 미니 소스를 메모리에서 검증·로딩합니다. 파일 추출이나 경로 탐색은 하지 않습니다."""
    global _IB_EMBEDDED_MODULE
    if _IB_EMBEDDED_MODULE is not None:
        return _IB_EMBEDDED_MODULE

    module_name = "metamanager_embedded_ib_v169"
    try:
        source_bytes = zlib.decompress(base64.b85decode(_IB_EMBEDDED_SOURCE_B85))
        actual_hash = hashlib.sha256(source_bytes).hexdigest()
        if not hmac.compare_digest(actual_hash, _IB_EMBEDDED_SOURCE_SHA256):
            raise ValueError("내장 IB 미니 코드의 무결성 확인에 실패했습니다.")

        source_text = source_bytes.decode("utf-8")
        module = types.ModuleType(module_name)
        module.__file__ = globals().get("__file__", sys.executable)
        module.__package__ = ""
        module.__dict__["__builtins__"] = __builtins__
        sys.modules[module_name] = module
        try:
            exec(
                compile(source_text, "<MetaManager:IB_Mini_v1.69>", "exec"),
                module.__dict__,
            )
        except Exception:
            sys.modules.pop(module_name, None)
            raise

        if not hasattr(module, "IBMiniManager"):
            raise ValueError("내장 IB 미니 시작 클래스를 찾지 못했습니다.")
        # 두 창이 같은 프로세스에서 Firebird 접속 환경을 임시 변경하므로
        # 반드시 하나의 공통 Lock을 사용해 sys.argv/환경변수 충돌을 막습니다.
        if hasattr(module, "_DB_CONNECT_ENV_LOCK"):
            module._DB_CONNECT_ENV_LOCK = _FIREBIRD_CONNECT_LOCK
        _IB_EMBEDDED_MODULE = module
        return module
    except Exception as error:
        write_debug(f"Embedded IB Mini load failed: {safe_err_msg(error)}", force=True)
        raise


def get_runtime_protected_paths():
    """디스크 정리에서 현재 PyInstaller 실행 리소스만 보호합니다."""
    paths = []
    if hasattr(sys, "_MEIPASS"):
        paths.append(Path(sys._MEIPASS))
    return paths


def get_log_path():
    return os.path.join(get_base_path(), "mpos_debug_log.txt")

# [LOG FIX] 로그 최적화: 핵심 정보만 기록
def write_debug(msg, force=False):
    """
    msg: 기록할 메시지
    force: True일 경우 무조건 기록 (에러 등), False일 경우 내부 정책에 따라 생략 가능
    """
    try:
        # [Filter] 너무 빈번한 로그 제외 (상태 체크 등)
        if not force:
            skip_keywords = ["FB Status Check", "ping", "RunCmd Result", "RunCmd: sc query"]
            if any(k in str(msg) for k in skip_keywords):
                return

        log_file = get_log_path()
        time_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        if isinstance(msg, bytes):
            try: safe_msg = msg.decode('cp949', errors='replace')
            except: safe_msg = str(msg)
        else:
            safe_msg = str(msg)
            
        with open(log_file, "a", encoding="utf-8-sig") as f:
            f.write(f"[{time_str}] {safe_msg}\n")
    except: pass

def safe_err_msg(e):
    try: return str(e)
    except: return "Unknown Error"

def option_setting_display_error(e):
    """옵션 복구 화면에는 내부 파일명을 노출하지 않습니다."""
    text = safe_err_msg(e)
    text = text.replace("SS_OPTION.txt.download", "옵션설정 임시 데이터")
    text = text.replace("SS_OPTION.txt.bak", "옵션설정 백업")
    text = text.replace("SS_OPTION.txt", "옵션설정")
    return text

# [CRITICAL] 프로그램 시작 시 충돌 로그 기록 함수
def setup_crash_logging():
    def handle_exception(exc_type, exc_value, exc_traceback):
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc_value, exc_traceback)
            return

        error_msg = "".join(traceback.format_exception(exc_type, exc_value, exc_traceback))
        write_debug(f"CRASH OCCURRED:\n{error_msg}", force=True) # 크래시는 무조건 기록
        
        log_path = os.path.join(get_base_path(), "crash_log.txt")
        try:
            with open(log_path, "a", encoding="utf-8-sig") as f:
                time_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                f.write(f"\n[{time_str}] CRASH REPORT:\n{error_msg}\n" + "-"*50 + "\n")
        except: pass
            
        try:
            ctypes.windll.user32.MessageBoxW(0, f"프로그램 오류가 발생했습니다.\n로그를 확인하세요.\n\n{str(exc_value)}", "치명적 오류", 0x10)
        except: pass
            
    sys.excepthook = handle_exception

setup_crash_logging()
if not (len(sys.argv) >= 3 and sys.argv[1] == "--execute-script"):
    write_debug("=== 프로그램 시작 (Version 1.47) ===", force=True)

def is_admin():
    try: return ctypes.windll.shell32.IsUserAnAdmin()
    except: return False

def run_as_admin():
    if is_admin():
        return True

    try:
        # Frozen EXE에서는 실행파일 경로를 인수로 다시 넘기지 않고,
        # 소스 실행에서는 Python에 스크립트 경로를 정확히 인용해 전달합니다.
        args = sys.argv[1:] if getattr(sys, 'frozen', False) else sys.argv
        params = subprocess.list2cmdline(args)
        result = ctypes.windll.shell32.ShellExecuteW(
            None, "runas", sys.executable, params, None, 1
        )
        if int(result) <= 32:
            raise RuntimeError(f"ShellExecuteW error code: {int(result)}")
    except Exception as e:
        write_debug(f"Admin request failed: {e}", force=True)
        try:
            ctypes.windll.user32.MessageBoxW(
                0,
                "관리자 권한으로 프로그램을 실행하지 못했습니다.",
                "실행 오류",
                0x10
            )
        except Exception:
            pass
        return False

    sys.exit(0)

# =============================================================================
# [레지스트리 함수]
# =============================================================================
def get_registry_sc_value():
    try:
        access_rights = winreg.KEY_READ | winreg.KEY_WOW64_32KEY
        key_path = r"SOFTWARE\CompanyName\ProgramName\Default"
        try:
            full_path = r"SOFTWARE\WOW6432Node\CompanyName\ProgramName\Default"
            hKey = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, full_path, 0, winreg.KEY_READ)
            value, _ = winreg.QueryValueEx(hKey, "SC")
            winreg.CloseKey(hKey)
            return str(value)
        except: pass
        try:
            hKey = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key_path, 0, access_rights)
            value, _ = winreg.QueryValueEx(hKey, "SC")
            winreg.CloseKey(hKey)
            return str(value)
        except: return "값 없음"
    except Exception as e:
        write_debug(f"Registry Error: {safe_err_msg(e)}")
        return "확인 불가"

# =============================================================================
# [DB 핵심 로직]
# =============================================================================
def read_file_safe(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as f: return f.readlines()
    except UnicodeDecodeError:
        try:
            with open(filepath, "r", encoding="cp949") as f: return f.readlines()
        except: return []
    except: return []


def decode_ss_option_bytes(data):
    """온라인/로컬 SS_OPTION 파일을 UTF-8 또는 CP949로 엄격하게 해석합니다."""
    if not isinstance(data, (bytes, bytearray)):
        raise ValueError("옵션설정 데이터 형식이 올바르지 않습니다.")
    if not data:
        raise ValueError("옵션설정 내용이 비어 있습니다.")

    raw = bytes(data)
    for encoding in ("utf-8-sig", "cp949"):
        try:
            return raw.decode(encoding), encoding
        except UnicodeDecodeError:
            continue
    raise ValueError("옵션설정 인코딩을 확인할 수 없습니다. UTF-8 또는 CP949 형식이 필요합니다.")


def normalize_ss_option_text(text):
    """줄바꿈/BOM/행 끝 공백 차이로 불필요한 교체가 발생하지 않게 비교용 문장을 만듭니다."""
    value = str(text).lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    lines = [line.rstrip() for line in value.split("\n")]
    return "\n".join(lines).strip()


def parse_valid_ss_option_statements(text):
    """허용된 SS_OPTION INSERT 문장만 검증해 실행 목록으로 돌려줍니다."""
    normalized = normalize_ss_option_text(text)
    if not normalized:
        raise ValueError("옵션설정 내용이 비어 있습니다.")
    if "\x00" in normalized:
        raise ValueError("옵션설정에 올바르지 않은 NULL 문자가 포함되어 있습니다.")
    if normalized.lstrip().lower().startswith(("<!doctype", "<html", "<?xml")):
        raise ValueError("옵션설정 대신 웹 오류 문서가 내려왔습니다.")

    statements = []
    for raw_statement in normalized.split(";"):
        # 첫 줄부터 시작하는 SQL 주석은 허용하되 실행 대상에서는 제외합니다.
        active_lines = []
        for line in raw_statement.splitlines():
            if line.lstrip().startswith("--"):
                continue
            active_lines.append(line)
        statement = "\n".join(active_lines).strip()
        if statement:
            statements.append(statement)

    if not statements:
        raise ValueError("실행할 옵션 SQL 문장이 없습니다.")
    if len(statements) > 10000:
        raise ValueError("옵션 SQL 문장 수가 비정상적으로 많습니다.")

    insert_pattern = re.compile(r"^INSERT\s+INTO\s+SS_OPTION\s*\(", re.IGNORECASE | re.DOTALL)
    for index, statement in enumerate(statements, 1):
        upper = statement.upper()
        if not insert_pattern.match(statement):
            raise ValueError(f"허용되지 않은 SQL 문장이 있습니다. ({index}번째 문장)")
        if "OPTION_IDX" not in upper or "VALUES" not in upper:
            raise ValueError(f"필수 OPTION_IDX/VALUES 정보가 없는 SQL 문장이 있습니다. ({index}번째 문장)")

    return statements


def validate_ss_option_script_text(text):
    """옵션 SQL의 실행 가능 여부와 문장 수를 확인합니다."""
    return len(parse_valid_ss_option_statements(text))


def get_ss_option_content_hash(text):
    normalized = normalize_ss_option_text(text)
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def load_valid_ss_option_file(path):
    """유효한 로컬 옵션 파일을 읽어 (lines, text, statement_count)를 반환합니다."""
    if not path or not os.path.isfile(path):
        return None
    try:
        data = Path(path).read_bytes()
        text, _ = decode_ss_option_bytes(data)
        statement_count = validate_ss_option_script_text(text)
        return text.splitlines(True), text, statement_count
    except Exception:
        return None


def replace_ss_option_file_atomic(local_path, remote_data):
    """기존 파일을 .bak으로 보관하고 같은 폴더에서 원자적으로 완전 교체합니다."""
    target = Path(local_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    temp_path = target.with_name(target.name + ".download")
    backup_path = target.with_name(target.name + ".bak")

    try:
        with open(str(temp_path), "wb") as stream:
            stream.write(remote_data)
            stream.flush()
            try:
                os.fsync(stream.fileno())
            except Exception:
                pass

        if target.exists():
            shutil.copy2(str(target), str(backup_path))
        os.replace(str(temp_path), str(target))
    finally:
        try:
            if temp_path.exists():
                temp_path.unlink()
        except Exception:
            pass

    return str(backup_path) if backup_path.exists() else ""


def update_ss_option_from_web(update_url, local_path, fallback_path=None, timeout=SS_OPTION_DOWNLOAD_TIMEOUT):
    """
    온라인 파일과 실제 내용을 비교·검증만 합니다.
    변경 파일의 실제 교체는 UI 안내창 확인 후 수행합니다.

    반환값: (status, lines, message, details)
      status: SAME / UPDATE_AVAILABLE / CREATE_AVAILABLE / OFFLINE / ERROR
    """
    fallback_result = None
    fallback_source = ""
    for candidate in (local_path, fallback_path):
        result = load_valid_ss_option_file(candidate)
        if result:
            fallback_result = result
            fallback_source = str(candidate)
            break

    try:
        cache_buster = int(time.time() * 1000)
        separator = "&" if "?" in update_url else "?"
        request_url = f"{update_url}{separator}_meta_cache={cache_buster}"
        request = urllib.request.Request(
            request_url,
            headers={
                "User-Agent": "MetaManager-Option-Setting-Updater/1.30g",
                "Accept": "text/plain, application/octet-stream;q=0.9, */*;q=0.1",
                "Cache-Control": "no-cache",
                "Pragma": "no-cache",
            },
            method="GET",
        )
        with urllib.request.urlopen(request, timeout=timeout) as response:
            remote_data = response.read(SS_OPTION_MAX_DOWNLOAD_SIZE + 1)

        if len(remote_data) > SS_OPTION_MAX_DOWNLOAD_SIZE:
            raise ValueError("온라인 옵션설정이 허용 크기(5MB)를 초과했습니다.")

        remote_text, remote_encoding = decode_ss_option_bytes(remote_data)
        remote_count = validate_ss_option_script_text(remote_text)
        remote_hash = get_ss_option_content_hash(remote_text)

        existing_result = load_valid_ss_option_file(local_path)
        compare_result = existing_result or fallback_result
        existing_hash = get_ss_option_content_hash(compare_result[1]) if compare_result else ""

        details = {
            "remote_hash": remote_hash,
            "existing_hash": existing_hash,
            "remote_count": remote_count,
            "remote_encoding": remote_encoding,
            "local_path": str(local_path),
            "fallback_source": fallback_source,
        }

        # 외부 파일이 없더라도 EXE에 포함된 옵션설정과 온라인 내용이 같으면
        # 변경 없음으로 판단하고 추가 안내 없이 바로 적용합니다.
        if compare_result and existing_hash == remote_hash:
            return (
                "SAME",
                compare_result[0],
                f"온라인 옵션설정과 현재 옵션설정이 동일합니다. ({remote_count}개 SQL)",
                details,
            )

        # 변경 또는 로컬 파일 부재 시에는 아직 파일을 건드리지 않습니다.
        # 사용자가 안내창을 확인한 뒤에만 원자적으로 완전 교체합니다.
        details["remote_data"] = remote_data
        details["local_existed"] = bool(existing_result)
        remote_lines = remote_text.splitlines(True)

        if existing_result:
            return (
                "UPDATE_AVAILABLE",
                remote_lines,
                f"온라인 옵션설정 변경사항이 발견되었습니다. ({remote_count}개 SQL)",
                details,
            )

        return (
            "CREATE_AVAILABLE",
            remote_lines,
            f"사용 가능한 현재 옵션설정이 없어 온라인 옵션설정 저장이 필요합니다. ({remote_count}개 SQL)",
            details,
        )

    except Exception as error:
        error_message = option_setting_display_error(error)
        if fallback_result:
            return (
                "OFFLINE",
                fallback_result[0],
                f"온라인 옵션설정 확인에 실패했습니다.\n{error_message}",
                {"fallback_source": fallback_source, "error": error_message},
            )
        return (
            "ERROR",
            [],
            f"온라인 확인에 실패했고 사용할 수 있는 옵션설정도 없습니다.\n{error_message}",
            {"error": error_message},
        )

def find_firebird_base_dirs():
    r"""
    Firebird 2.5 설치 경로 후보.
    32bit / 64bit OS 차이 때문에 Program Files, Program Files (x86)을 모두 확인합니다.
    """
    candidates = []

    fixed_paths = [
        r"C:\Program Files\Firebird\Firebird_2_5",
        r"C:\Program Files (x86)\Firebird\Firebird_2_5",
    ]

    for p in fixed_paths:
        candidates.append(p)

    # 환경변수 기반 보강
    env_bases = [
        os.environ.get("ProgramW6432"),
        os.environ.get("ProgramFiles"),
        os.environ.get("ProgramFiles(x86)"),
    ]

    for base in env_bases:
        if base:
            candidates.append(os.path.join(base, r"Firebird\Firebird_2_5"))

    # 중복 제거
    result = []
    seen = set()
    for p in candidates:
        try:
            norm = os.path.normpath(p)
            key = norm.lower()
            if key not in seen:
                seen.add(key)
                result.append(norm)
        except:
            pass

    return result


def clean_alias_value(raw_value):
    r"""
    alias.conf의 우측 경로값을 정리합니다.
    예:
      MPOS_SVR = D:\MPOS\Data\MPOS_SVR.FDB
      MPOS_SVR = "D:\Program Files\Data\MPOS_SVR.FDB"
    """
    if raw_value is None:
        return ""

    value = str(raw_value).strip()

    # 따옴표 제거
    value = value.strip('"').strip("'").strip()

    # 주석이 뒤에 붙은 경우 제거
    # 단, 경로 중간의 공백은 유지해야 하므로 조심해서 처리
    for marker in [" #", "\t#", " ;", "\t;"]:
        idx = value.find(marker)
        if idx >= 0:
            value = value[:idx].strip()

    value = value.strip('"').strip("'").strip()
    value = os.path.expandvars(value)

    return value


def find_mpos_db_info():
    r"""
    MPOS_SVR DB 경로를 Firebird alias.conf에서만 찾습니다.

    중요:
    - DB 경로를 C:\MPOS\Data 등으로 추측하지 않습니다.
    - 127.0.0.1:MPOS_SVR도 반환하지 않습니다.
    - alias.conf 안의 MPOS_SVR 절대경로만 인정합니다.
    """
    target_alias = "MPOS_SVR"

    for base in find_firebird_base_dirs():
        aliases_conf = os.path.join(base, "aliases.conf")

        if not os.path.isfile(aliases_conf):
            continue

        write_debug(f"Checking aliases.conf: {aliases_conf}", force=True)

        lines = read_file_safe(aliases_conf)

        for line in lines:
            raw_line = line.strip()

            if not raw_line:
                continue

            if raw_line.startswith("#") or raw_line.startswith(";"):
                continue

            if "=" not in raw_line:
                continue

            alias_name, alias_value = raw_line.split("=", 1)
            alias_name = alias_name.strip()

            if alias_name.upper() != target_alias:
                continue

            db_path = clean_alias_value(alias_value)

            if not db_path:
                write_debug(f"Alias found but empty value: {raw_line}", force=True)
                return target_alias, None

            # 상대경로면 Firebird 설치폴더 기준으로 절대경로화
            # 하지만 현장 기준은 대부분 절대경로입니다.
            if not os.path.isabs(db_path):
                db_path = os.path.normpath(os.path.join(base, db_path))
            else:
                db_path = os.path.normpath(db_path)

            write_debug(f"DB Path Found From alias.conf: {db_path}", force=True)

            if os.path.exists(db_path):
                return target_alias, db_path

            write_debug(f"Alias DB path does not exist: {db_path}", force=True)
            return target_alias, db_path

    write_debug("MPOS_SVR not found in Firebird aliases.conf", force=True)
    return None, None

def get_short_path_name(long_name):
    try:
        if not long_name: return long_name
        try: abs_path = os.path.abspath(long_name)
        except: abs_path = long_name
        prefix = "\\\\?\\"
        if not abs_path.startswith(prefix): input_path = prefix + abs_path
        else: input_path = abs_path
        buffer_size = 300
        buffer = ctypes.create_unicode_buffer(buffer_size)
        get_short = ctypes.windll.kernel32.GetShortPathNameW
        res = get_short(input_path, buffer, buffer_size)
        if res > buffer_size:
            buffer = ctypes.create_unicode_buffer(res)
            get_short(input_path, buffer, res)
        short_path = buffer.value
        if short_path.startswith(prefix): return short_path[4:]
        return short_path
    except: return long_name

def get_db_path_bytes(path):
    if not path: return None
    try:
        short_path = get_short_path_name(path)
        if short_path and short_path != path:
            try: return short_path.encode('ascii')
            except: pass
        return path.encode('mbcs', errors='replace')
    except:
        return path.encode('utf-8', errors='replace')

_LAST_DB_CONNECTION_ERROR = ""
_LAST_DB_CONNECTION_ATTEMPTS = []
_DB_TARGET_LOCK = threading.RLock()
_SESSION_DB_HOST = None


def get_session_db_host():
    with _DB_TARGET_LOCK:
        return _SESSION_DB_HOST


def set_session_db_host(host):
    """프로세스 메모리에만 연결 대상을 보관합니다. 재시작하면 로컬로 돌아갑니다."""
    global _SESSION_DB_HOST
    with _DB_TARGET_LOCK:
        _SESSION_DB_HOST = host or None


def validate_main_db_host(value):
    host = str(value or "").strip()
    if (not host or len(host) > 253 or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.\-]*", host)
            or ".." in host or host.endswith(".")
            or any(part.startswith("-") or part.endswith("-") for part in host.split("."))):
        raise ValueError("컴퓨터명 또는 IPv4 주소만 입력하세요. 포트와 DB 경로는 입력하지 않습니다.")
    if host.lower() == "localhost" or host.startswith("127."):
        raise ValueError("메인 포스의 컴퓨터명 또는 IP를 입력하세요. localhost는 현재 PC입니다.")
    return host


def probe_main_db_host(host):
    """대상 DB에 읽기 전용 쿼리로 접속을 확인하고 연결을 즉시 닫습니다."""
    host = validate_main_db_host(host)
    con, cur = _connect_firebird(f"메인연결 {host}:MPOS_SVR", host, "MPOS_SVR", timeout=8)
    if not con:
        return False, get_db_connection_failure_message()
    try:
        cur.execute(
            "SELECT COUNT(*) FROM RDB$RELATIONS "
            "WHERE RDB$RELATION_NAME IN ('OS_MASTER', 'SS_OPTION', 'OC_REGISTER')"
        )
        row = cur.fetchone()
        if not row or int(row[0]) != 3:
            raise RuntimeError("연결된 DB에서 MPOS 필수 테이블을 확인하지 못했습니다.")
        return True, ""
    except Exception as error:
        return False, _sanitize_db_error(error)
    finally:
        try:
            con.close()
        except Exception:
            pass

# firebirdsql 1.2.0은 Windows 접속 패킷에 USERNAME, COMPUTERNAME,
# sys.argv[0]을 연결 문자셋으로 인코딩합니다. 해당 값에 한글 등 WIN1252에 없는
# 문자가 있으면 DB 서버에 접속하기도 전에 UnicodeEncodeError가 발생할 수 있습니다.
# 환경변수와 sys.argv는 프로세스 전역이므로 잠금 안에서 접속 순간에만 안전값으로
# 바꾸고, 접속 완료/실패 후 반드시 원래 값으로 복원합니다.
_FIREBIRD_CONNECT_LOCK = threading.RLock()
_FIREBIRD_IDENTITY_ENV_KEYS = (
    "USERNAME", "USER", "LOGNAME", "COMPUTERNAME", "HOSTNAME"
)


def _ascii_firebird_client_value(value, fallback, max_length=80):
    """Firebird 접속 메타정보에 사용할 짧은 ASCII 문자열을 만듭니다."""
    try:
        text = unicodedata.normalize("NFKD", str(value or ""))
    except Exception:
        text = str(value or "")

    try:
        text = text.encode("ascii", errors="ignore").decode("ascii")
    except Exception:
        text = ""

    text = re.sub(r"[^A-Za-z0-9._-]+", "_", text).strip("._-")
    if not text:
        text = fallback
    return text[:max_length]


def _firebird_connect_ascii_safe(connect_kwargs):
    """
    firebirdsql이 접속 패킷에 넣는 로컬 사용자명/컴퓨터명/프로세스명을
    ASCII 안전값으로 잠시 바꿔 접속하고 즉시 원복합니다.

    DB 로그인 계정(SYSDBA), DB 경로, Windows 계정 자체는 변경하지 않습니다.
    """
    with _FIREBIRD_CONNECT_LOCK:
        old_env = {key: os.environ.get(key) for key in _FIREBIRD_IDENTITY_ENV_KEYS}
        had_argv0 = bool(sys.argv)
        old_argv0 = sys.argv[0] if had_argv0 else None

        try:
            source_user = (
                old_env.get("USERNAME") or old_env.get("USER") or
                old_env.get("LOGNAME") or ""
            )
            source_host = old_env.get("COMPUTERNAME") or old_env.get("HOSTNAME")
            if not source_host:
                try:
                    source_host = socket.gethostname()
                except Exception:
                    source_host = ""

            safe_user = _ascii_firebird_client_value(source_user, "MPOS_User", 63)
            safe_host = _ascii_firebird_client_value(source_host, "MPOS-PC", 63)

            os.environ["USERNAME"] = safe_user
            os.environ["USER"] = safe_user
            os.environ["LOGNAME"] = safe_user
            os.environ["COMPUTERNAME"] = safe_host
            os.environ["HOSTNAME"] = safe_host

            if had_argv0:
                process_name = str(old_argv0 or "").replace("\\", "/").rsplit("/", 1)[-1]
                fallback_name = "MetaManager.exe" if getattr(sys, "frozen", False) else "MetaManager.py"
                sys.argv[0] = _ascii_firebird_client_value(
                    process_name, fallback_name, 120
                )

            return fb.connect(**connect_kwargs)
        finally:
            if had_argv0:
                sys.argv[0] = old_argv0

            for key, value in old_env.items():
                try:
                    if value is None:
                        os.environ.pop(key, None)
                    else:
                        os.environ[key] = value
                except Exception:
                    pass


def _sanitize_db_error(error):
    """DB 오류에서 비밀번호 등 민감 문자열을 제거합니다."""
    msg = safe_err_msg(error)
    for secret in ("masterkey", "SYSDBA"):
        msg = msg.replace(secret, "******")
        msg = msg.replace(secret.lower(), "******")
    return msg.strip()



def get_db_connection_failure_message():
    base = "DB 접속에 실패했습니다. Firebird 서비스와 MPOS_SVR 연결 상태를 확인하세요."
    if _LAST_DB_CONNECTION_ERROR:
        return f"{base}\n\n마지막 오류: {_LAST_DB_CONNECTION_ERROR[:500]}"
    return base


def _connect_firebird(label, host, database, timeout=None):
    global _LAST_DB_CONNECTION_ERROR, _LAST_DB_CONNECTION_ATTEMPTS

    con = None
    try:
        connect_kwargs = {
            "host": host,
            "port": 3050,
            "database": database,
            "user": "SYSDBA",
            "password": "masterkey",
            "charset": "WIN1252",
        }
        if timeout is not None:
            connect_kwargs["timeout"] = timeout
        con = _firebird_connect_ascii_safe(connect_kwargs)
        cur = con.cursor()
        write_debug(f"DB Connection Success: {label}", force=True)
        return con, cur
    except Exception as e:
        try:
            if con:
                con.close()
        except:
            pass
        err = _sanitize_db_error(e)
        _LAST_DB_CONNECTION_ERROR = err
        _LAST_DB_CONNECTION_ATTEMPTS.append(f"{label}: {err}")
        write_debug(f"DB Connection Failed [{label}]: {err}", force=True)
        return None, None


def get_safe_db_connection():
    """
    Firebird 2.5 연결 호환성 보강판.

    - Alias 접속을 먼저 시도하고 실패하면 실제 경로/짧은 경로를 시도합니다.
    - 모든 접속 시도는 firebirdsql 접속 패킷용 로컬 식별정보만 ASCII로 임시 보정합니다.
    - DB 로그인 계정, DB 경로, 실제 Windows 계정 및 컴퓨터 설정은 변경하지 않습니다.
    """
    global _LAST_DB_CONNECTION_ERROR, _LAST_DB_CONNECTION_ATTEMPTS
    _LAST_DB_CONNECTION_ERROR = ""
    _LAST_DB_CONNECTION_ATTEMPTS = []

    try:
        driver_version = getattr(fb, '__version__', 'unknown')
        write_debug(f"firebirdsql runtime version: {driver_version}", force=True)
    except:
        pass

    remote_host = get_session_db_host()
    if remote_host:
        # 원격 실패 시 로컬 DB로 넘어가면 다른 매장의 데이터가 바뀔 수 있습니다.
        con, cur = _connect_firebird(
            f"메인연결 {remote_host}:MPOS_SVR", remote_host, "MPOS_SVR", timeout=8
        )
        if con:
            return con, cur
        return None, None

    alias_name, db_path = find_mpos_db_info()

    attempts = [
        ("127.0.0.1 + Alias", "127.0.0.1", alias_name or "MPOS_SVR"),
        ("localhost + Alias", "localhost", alias_name or "MPOS_SVR"),
    ]

    if db_path:
        attempts.extend([
            ("127.0.0.1 + DB absolute path", "127.0.0.1", db_path),
            ("localhost + DB absolute path", "localhost", db_path),
        ])

        short_path = get_short_path_name(db_path)
        if short_path and short_path != db_path:
            attempts.append(("127.0.0.1 + DB short path", "127.0.0.1", short_path))

        path_bytes = get_db_path_bytes(db_path)
        if path_bytes:
            attempts.append(("127.0.0.1 + DB path bytes", "127.0.0.1", path_bytes))

    seen = set()
    for label, host, database in attempts:
        key = (host, repr(database))
        if key in seen:
            continue
        seen.add(key)
        con, cur = _connect_firebird(label, host, database)
        if con:
            return con, cur

    write_debug(
        "All DB connection methods failed:\n" + "\n".join(_LAST_DB_CONNECTION_ATTEMPTS),
        force=True
    )
    return None, None

def manual_decode(val):
    if val is None: return ""
    if isinstance(val, str): return val
    if isinstance(val, bytes):
        try: return val.decode('cp949')
        except: 
            try: return val.decode('cp1252')
            except: return str(val)
    return str(val)

def manual_encode(val):
    if val is None: return None
    if isinstance(val, bytes): return val
    return str(val).encode('cp949', errors='replace')
    
def ensure_ss_option_pos_002_y(cur, log_func=None, force=False):
    """
    SS_OPTION_POS 보정:
    1) force=True일 때는 OP_IDX='002', OP_POS_NO='001' 값을 무조건 Y로 보정합니다.
       - DB삭제에서 옵션 삭제 후 기본 옵션 복원 시 사용
    2) force=False일 때는 OP_IDX 001, 002의 OP_SET_YN 값이 모두 N이면
       OP_IDX='002' 값을 Y로 보정합니다.
       - 옵션누락 복구 시 사용

    주의:
    OP_UPD_DT에는 Python 날짜 문자열을 넣지 않고 Firebird CURRENT_TIMESTAMP를 사용합니다.
    Firebird 2.5에서 마이크로초 6자리 문자열이 conversion error를 일으킬 수 있기 때문입니다.
    """
    try:
        pos_no = '001'

        def log(msg):
            try:
                if log_func:
                    log_func(msg)
            except:
                pass

        def norm_val(v):
            try:
                return manual_decode(v).strip().upper()
            except:
                return str(v).strip().upper()

        cur.execute(
            "SELECT OP_SET_YN FROM SS_OPTION_POS WHERE OP_IDX = ? AND OP_POS_NO = ?",
            ('001', pos_no)
        )
        row_001 = cur.fetchone()

        cur.execute(
            "SELECT OP_SET_YN FROM SS_OPTION_POS WHERE OP_IDX = ? AND OP_POS_NO = ?",
            ('002', pos_no)
        )
        row_002 = cur.fetchone()

        val_001 = norm_val(row_001[0]) if row_001 else ''
        val_002 = norm_val(row_002[0]) if row_002 else ''

        need_fix = False

        if force:
            need_fix = True
        else:
            if val_001 == 'N' and val_002 == 'N':
                need_fix = True

        if not need_fix:
            return

        if row_002:
            cur.execute(
                """
                UPDATE SS_OPTION_POS
                   SET OP_SET_YN = 'Y',
                       SEND_YN = 'N',
                       OP_UPD_DT = CURRENT_TIMESTAMP,
                       OP_UPD_EMPNO = ''
                 WHERE OP_IDX = '002'
                   AND OP_POS_NO = ?
                """,
                (pos_no,)
            )
            log("SS_OPTION_POS 보정 완료: OP_IDX 002 / OP_SET_YN = Y")
        else:
            cur.execute(
                """
                INSERT INTO SS_OPTION_POS
                    (OP_IDX, OP_POS_NO, OP_SET_YN, SEND_YN, OP_UPD_DT, OP_UPD_EMPNO)
                VALUES
                    ('002', ?, 'Y', 'N', CURRENT_TIMESTAMP, '')
                """,
                (pos_no,)
            )
            log("SS_OPTION_POS 보정 완료: OP_IDX 002 신규 생성 / OP_SET_YN = Y")

    except Exception as e:
        raise Exception(f"SS_OPTION_POS OP_IDX 002 보정 실패: {safe_err_msg(e)}")   

# =============================================================================
# [UI Components]
# =============================================================================
class KoreanTextEdit(QTextEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
    def contextMenuEvent(self, event):
        menu = QMenu(self)
        if not self.isReadOnly():
            action_cut = menu.addAction("잘라내기")
            action_cut.triggered.connect(self.cut)
            if not self.textCursor().hasSelection(): action_cut.setEnabled(False)
        action_copy = menu.addAction("복사")
        action_copy.triggered.connect(self.copy)
        if not self.textCursor().hasSelection(): action_copy.setEnabled(False)
        if not self.isReadOnly():
            action_paste = menu.addAction("붙여넣기")
            action_paste.triggered.connect(self.paste)
            if not QApplication.clipboard().text(): action_paste.setEnabled(False)
        menu.addSeparator()
        action_select_all = menu.addAction("모두 선택")
        action_select_all.triggered.connect(self.selectAll)
        menu.exec_(event.globalPos())

class KoreanLineEdit(QLineEdit):
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
    def contextMenuEvent(self, event):
        menu = QMenu(self)
        if not self.isReadOnly():
            action_cut = menu.addAction("잘라내기")
            action_cut.triggered.connect(self.cut)
            if not self.hasSelectedText(): action_cut.setEnabled(False)
        action_copy = menu.addAction("복사")
        action_copy.triggered.connect(self.copy)
        if not self.hasSelectedText(): action_copy.setEnabled(False)
        if not self.isReadOnly():
            action_paste = menu.addAction("붙여넣기")
            action_paste.triggered.connect(self.paste)
            if not QApplication.clipboard().text(): action_paste.setEnabled(False)
        menu.addSeparator()
        action_select_all = menu.addAction("모두 선택")
        action_select_all.triggered.connect(self.selectAll)
        menu.exec_(event.globalPos())

class KoreanDelegate(QStyledItemDelegate):
    def createEditor(self, parent, option, index):
        editor = KoreanLineEdit("", parent)
        return editor

# [Added] Clickable Label for Status Bar
class ClickableLabel(QLabel):
    clicked = pyqtSignal()
    def mousePressEvent(self, event):
        self.clicked.emit()
        super().mousePressEvent(event)

class StyledDateEdit(QDateEdit):
    """같은 달력 디자인을 사용하고 날짜 숫자 영역 클릭으로도 달력을 엽니다."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setCalendarPopup(True)
        self.setDisplayFormat("yyyy-MM-dd")
        self.setDate(QDate.currentDate())
        self.setFixedWidth(156)
        self.setFixedHeight(36)
        self.setToolTip("날짜 숫자를 클릭하면 달력이 열립니다. YYYYMMDD 숫자 입력·붙여넣기도 가능합니다.")
        self.setStyleSheet(
            "QDateEdit { background:#ffffff; color:#243447; border:1px solid #a9bbca; "
            "border-radius:6px; padding:4px 8px; font-size:13px; }"
            "QDateEdit:focus { border:2px solid #2d82bd; }"
            "QDateEdit::drop-down { width:26px; border-left:1px solid #d4dfe7; "
            "background:#eef5fa; border-top-right-radius:6px; border-bottom-right-radius:6px; }"
        )
        calendar = QCalendarWidget(self)
        calendar.setLocale(QLocale(QLocale.Korean, QLocale.SouthKorea))
        calendar.setFirstDayOfWeek(Qt.Sunday)
        calendar.setVerticalHeaderFormat(QCalendarWidget.NoVerticalHeader)
        calendar.setHorizontalHeaderFormat(QCalendarWidget.ShortDayNames)
        calendar.setGridVisible(False)
        calendar.setStyleSheet(
            "QCalendarWidget { background:#ffffff; color:#243447; border:1px solid #b8cad8; }"
            "QCalendarWidget QWidget#qt_calendar_navigationbar { background:#eaf3fa; }"
            "QCalendarWidget QToolButton { color:#174b70; font-weight:bold; "
            "background:transparent; border:0; padding:5px; }"
            "QCalendarWidget QToolButton:hover { background:#d5e9f7; border-radius:4px; }"
            "QCalendarWidget QAbstractItemView { selection-background-color:#2879ad; "
            "selection-color:white; outline:0; }"
        )
        self.setCalendarWidget(calendar)
        self.lineEdit().installEventFilter(self)
        self._typed_digits = ""
        self._digit_timer = QTimer(self)
        self._digit_timer.setSingleShot(True)
        self._digit_timer.timeout.connect(self._clear_typed_digits)

    def _clear_typed_digits(self):
        self._typed_digits = ""
        self.setDate(self.date())

    def focusOutEvent(self, event):
        if self._typed_digits:
            self._clear_typed_digits()
        super().focusOutEvent(event)

    def eventFilter(self, watched, event):
        if watched is self.lineEdit():
            if event.type() == QEvent.MouseButtonRelease and event.button() == Qt.LeftButton:
                QTimer.singleShot(0, self._open_calendar_popup)
            elif event.type() == QEvent.KeyPress and self._handle_date_key(event):
                return True
        return super().eventFilter(watched, event)

    def mousePressEvent(self, event):
        super().mousePressEvent(event)
        if event.button() == Qt.LeftButton:
            QTimer.singleShot(0, self._open_calendar_popup)

    def _open_calendar_popup(self):
        popup = self.calendarWidget().parentWidget()
        if popup.isVisible():
            return
        popup.adjustSize()
        origin = self.mapToGlobal(QPoint(0, self.height()))
        screen = QApplication.desktop().availableGeometry(self)
        x = max(screen.left(), min(origin.x(), screen.right() - popup.width() + 1))
        y = origin.y()
        if y + popup.height() > screen.bottom():
            y = self.mapToGlobal(QPoint(0, 0)).y() - popup.height()
        popup.move(x, max(screen.top(), y))
        popup.show()
        popup.raise_()

    def keyPressEvent(self, event):
        if self._handle_date_key(event):
            return
        super().keyPressEvent(event)

    def _handle_date_key(self, event):
        if event.key() == Qt.Key_Escape and self._typed_digits:
            self._clear_typed_digits()
            event.accept()
            return True
        if event.matches(QKeySequence.Paste):
            digits = re.sub(r"\D", "", QApplication.clipboard().text())
            if len(digits) == 8:
                parsed = QDate.fromString(digits, "yyyyMMdd")
                if parsed.isValid():
                    self._typed_digits = ""
                    self.setDate(parsed)
                    event.accept()
                    return True
        if event.text().isdigit() and len(event.text()) == 1 and not (event.modifiers() & (Qt.ControlModifier | Qt.AltModifier)):
            self._typed_digits = (self._typed_digits + event.text())[-8:]
            if len(self._typed_digits) == 8:
                parsed = QDate.fromString(self._typed_digits, "yyyyMMdd")
                self._typed_digits = ""
                self._digit_timer.stop()
                self.setDate(parsed if parsed.isValid() else self.date())
            else:
                self.lineEdit().setText(self._typed_digits)
                self._digit_timer.start(4000)
            event.accept()
            return True
        if self._typed_digits:
            self._clear_typed_digits()
        return False

class PasswordDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("보안 인증")
        self.setFixedSize(240, 140)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)
        lbl = QLabel("암호를 입력하세요")
        lbl.setAlignment(Qt.AlignCenter)
        lbl.setStyleSheet("font-size:14px; font-weight:bold; color:#2c3e50;")
        layout.addWidget(lbl)
        self.pw = QLineEdit()
        self.pw.setEchoMode(QLineEdit.Password)
        self.pw.setPlaceholderText("암호 입력")
        self.pw.setMinimumHeight(30)
        self.pw.setStyleSheet("padding:4px; font-size:13px; border:2px solid #3498db; border-radius:8px;")
        self.pw.setFocus()
        layout.addWidget(self.pw)
        btns = QHBoxLayout()
        ok = QPushButton("확인")
        cancel = QPushButton("취소")
        ok.setFixedSize(80, 30)
        cancel.setFixedSize(80, 30)
        ok.setStyleSheet("QPushButton{background:#3f7894; color:white; font-weight:bold; font-size:12px; border:0; border-radius:6px;} QPushButton:hover{background:#5089a4;}")
        cancel.setStyleSheet("QPushButton{background:#66798b; color:white; font-weight:bold; font-size:12px; border:0; border-radius:6px;} QPushButton:hover{background:#788d9f;}")
        btns.addWidget(ok)
        btns.addWidget(cancel)
        layout.addLayout(btns)
        ok.clicked.connect(self.accept)
        cancel.clicked.connect(self.reject)
        self.pw.returnPressed.connect(self.accept)
    def get_pw(self): return self.pw.text()

QtMessageBox = QMessageBox
class QMessageBox(QtMessageBox):
    """팝업을 만들 때 버튼 언어를 정해 Qt 표시 중 레이아웃 변경을 피합니다."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._localize_buttons()

    def _localize_buttons(self):
        for button_type, caption in ((QtMessageBox.Yes, "예"), (QtMessageBox.No, "아니요"),
                                     (QtMessageBox.Ok, "확인"), (QtMessageBox.Cancel, "취소")):
            button = self.button(button_type)
            if button is not None:
                button.setText(caption)

    @staticmethod
    def _show(icon, parent, title, text, buttons, default_button):
        lines = []
        for line in str(text).split("\n"):
            lines.extend(textwrap.wrap(line, width=28, break_long_words=True,
                                       break_on_hyphens=False) if line else [""])
        display_icon = QtMessageBox.NoIcon if icon == QtMessageBox.Question else icon
        box = QMessageBox(display_icon, title, "\n".join(lines), buttons, parent)
        box.setTextFormat(Qt.PlainText)
        if default_button != QtMessageBox.NoButton:
            box.setDefaultButton(default_button)
        return box.exec_()

    @staticmethod
    def question(parent, title, text, buttons=QtMessageBox.Yes | QtMessageBox.No,
                 defaultButton=QtMessageBox.NoButton):
        return QMessageBox._show(QtMessageBox.Question, parent, title, text, buttons, defaultButton)

    @staticmethod
    def information(parent, title, text, buttons=QtMessageBox.Ok,
                    defaultButton=QtMessageBox.NoButton):
        return QMessageBox._show(QtMessageBox.Information, parent, title, text, buttons, defaultButton)

    @staticmethod
    def warning(parent, title, text, buttons=QtMessageBox.Ok,
                defaultButton=QtMessageBox.NoButton):
        return QMessageBox._show(QtMessageBox.Warning, parent, title, text, buttons, defaultButton)

    @staticmethod
    def critical(parent, title, text, buttons=QtMessageBox.Ok,
                 defaultButton=QtMessageBox.NoButton):
        return QMessageBox._show(QtMessageBox.Critical, parent, title, text, buttons, defaultButton)

def apply_dialog_theme(app):
    """기본 Qt 메시지 팝업을 메타매니저 색상으로 통일합니다."""
    app.setStyleSheet(app.styleSheet() + """
        QMessageBox { background:#f6fafc; }
        QMessageBox QLabel { color:#223344; font-size:12px; }
        QMessageBox QPushButton {
            min-width:56px; min-height:26px; padding:1px 8px;
            background:#4a819c; color:white; border:0; border-radius:5px;
            font-size:12px; font-weight:bold;
        }
        QMessageBox QPushButton:hover { background:#5a93ac; }
        QMessageBox QPushButton:default { background:#315f78; }
        QMessageBox QPushButton:default:hover { background:#42738c; }
    """)

# =============================================================================
# [Threads & Workers]
# =============================================================================
class PingWorker(QThread):
    ping_signal = pyqtSignal(str)

    def run(self):
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        while not self.isInterruptionRequested():
            try:
                cmd = ["ping", "168.126.63.1", "-n", "1", "-w", "1000"]
                res = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    encoding='cp949',
                    startupinfo=startupinfo,
                    creationflags=subprocess.CREATE_NO_WINDOW
                )
                match = re.search(r'[=<]\s*(\d+)\s*ms', res.stdout, re.IGNORECASE)
                if match:
                    self.ping_signal.emit(f"{match.group(1)}ms")
                elif "TTL=" in res.stdout.upper():
                    self.ping_signal.emit("1ms 미만")
                else:
                    self.ping_signal.emit("Timeout")
            except Exception:
                self.ping_signal.emit("Error")
            self.msleep(1000)

class ExternalRunner(QThread):
    finished_signal = pyqtSignal()
    def __init__(self, exe_path):
        super().__init__()
        self.exe_path = exe_path
    def run(self):
        try:
            write_debug(f"Launching External: {self.exe_path}", force=True)
            if self.exe_path.lower().endswith('.py'):
                # [Fix for EXE Loop] .py 파일 실행 시 EXE가 재실행되는 문제 해결
                # EXE 환경(Frozen)에서는 sys.executable이 EXE 파일 자체를 가리킴.
                # 따라서, EXE에 특수 인자(--execute-script)를 주어 실행하게 하고,
                # 메인 진입점에서 이 인자를 감지하여 해당 스크립트를 runpy로 실행하도록 함.
                if getattr(sys, 'frozen', False):
                    # EXE 환경: 현재 EXE를 호출하되, 특수 인자 전달
                    process = subprocess.Popen([sys.executable, "--execute-script", self.exe_path])
                else:
                    # 개발(Source) 환경: 현재 파이썬 인터프리터 사용
                    process = subprocess.Popen([sys.executable, self.exe_path])
            else:
                # 일반 EXE 파일 실행
                process = subprocess.Popen([self.exe_path])
            process.wait()
        except Exception as e:
            write_debug(f"External Run Error: {e}", force=True)
        finally:
            self.finished_signal.emit()

class DiskCleanupCancelled(Exception):
    """사용자가 디스크 정리 중지를 요청했을 때 사용하는 내부 예외입니다."""


class DiskCleanupWorker(QThread):
    log_signal = pyqtSignal(str)
    finished_signal = pyqtSignal(str, str)  # message, status

    MOVEFILE_DELAY_UNTIL_REBOOT = 0x00000004
    INVALID_FILE_ATTRIBUTES = 0xFFFFFFFF
    FILE_ATTRIBUTE_READONLY = 0x00000001
    FILE_ATTRIBUTE_HIDDEN = 0x00000002
    FILE_ATTRIBUTE_SYSTEM = 0x00000004
    FILE_ATTRIBUTE_NORMAL = 0x00000080

    def __init__(self):
        super().__init__()
        self._stop_requested = False
        self.deleted_items = 0
        self.failed_paths = []
        self.pending_reboot_paths = []
        self.forced_target_count = 0
        self.forced_deleted_count = 0
        self.forced_reboot_count = 0
        self.protected_skip_count = 0
        self.protected_paths = get_runtime_protected_paths()

    def request_stop(self):
        self._stop_requested = True
        try:
            self.requestInterruption()
        except Exception:
            pass

    def _stop_pending(self):
        try:
            return self._stop_requested or self.isInterruptionRequested()
        except Exception:
            return self._stop_requested

    def _ensure_not_stopped(self):
        if self._stop_pending():
            raise DiskCleanupCancelled()

    def _safe_path(self, value):
        if not value:
            return None
        try:
            return Path(os.path.expandvars(str(value))).expanduser()
        except Exception:
            return None

    def _path_key(self, path):
        try:
            return os.path.normcase(os.path.abspath(os.path.normpath(str(path))))
        except Exception:
            return str(path).lower()

    def _is_protected_path(self, path):
        """현재 실행 리소스와 겹치는 경로인지 양방향으로 확인합니다."""
        candidate = self._safe_path(path)
        if not candidate:
            return False
        candidate_key = self._path_key(candidate)
        for protected in self.protected_paths:
            protected_key = self._path_key(protected)
            try:
                common = os.path.commonpath([candidate_key, protected_key])
                if common == protected_key or common == candidate_key:
                    return True
            except Exception:
                if candidate_key == protected_key:
                    return True
        return False

    def _skip_protected_path(self, path, context="정리"):
        if not self._is_protected_path(path):
            return False
        self.protected_skip_count += 1
        self.log_signal.emit(f"안전 제외({context}): 실행 중인 프로그램 리소스")
        write_debug(f"Disk cleanup protected path skipped: {path}", force=True)
        return True

    def _win_path_state(self, path):
        """경로가 접근 거부 상태여도 삭제 대상으로 유지할 수 있게 상태를 구분합니다."""
        path = self._safe_path(path)
        if not path:
            return "MISSING"
        if os.name == "nt":
            try:
                kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
                get_attrs = kernel32.GetFileAttributesW
                get_attrs.argtypes = [ctypes.c_wchar_p]
                get_attrs.restype = ctypes.c_uint32
                ctypes.set_last_error(0)
                attrs = get_attrs(str(path))
                if attrs != self.INVALID_FILE_ATTRIBUTES:
                    return "EXISTS"
                error_code = ctypes.get_last_error()
                if error_code in (5, 32, 33):
                    return "ACCESS_DENIED"
                return "MISSING"
            except Exception:
                pass
        try:
            return "EXISTS" if os.path.lexists(str(path)) else "MISSING"
        except PermissionError:
            return "ACCESS_DENIED"
        except Exception:
            return "MISSING"

    def _win_path_exists(self, path):
        return self._win_path_state(path) != "MISSING"

    def _is_users_profile_path(self, path):
        path = self._safe_path(path)
        if not path:
            return False
        users_root = self._safe_path(os.path.expandvars(r"%SystemDrive%\Users"))
        if not users_root:
            users_root = Path(r"C:\Users")
        try:
            key = self._path_key(path)
            root_key = self._path_key(users_root).rstrip("\\/")
            return key == root_key or key.startswith(root_key + os.sep)
        except Exception:
            return False

    def _add_user_dir(self, store, path, require_exists=False):
        path = self._safe_path(path)
        if not path or not self._is_users_profile_path(path):
            return
        try:
            if require_exists and not self._win_path_exists(path):
                return
            if path.is_symlink():
                return
        except Exception:
            if require_exists:
                return
        store[self._path_key(path)] = path

    def _collect_registry_profiles(self, store):
        reg_path = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\ProfileList"
        view_flags = []
        for flag_name in ("KEY_WOW64_64KEY", "KEY_WOW64_32KEY"):
            flag = getattr(winreg, flag_name, 0)
            if flag not in view_flags:
                view_flags.append(flag)
        if not view_flags:
            view_flags = [0]

        for view_flag in view_flags:
            self._ensure_not_stopped()
            try:
                with winreg.OpenKey(
                    winreg.HKEY_LOCAL_MACHINE,
                    reg_path,
                    0,
                    winreg.KEY_READ | view_flag
                ) as root_key:
                    index = 0
                    while True:
                        self._ensure_not_stopped()
                        try:
                            sid_name = winreg.EnumKey(root_key, index)
                        except OSError:
                            break
                        index += 1
                        try:
                            with winreg.OpenKey(root_key, sid_name) as sid_key:
                                value, _ = winreg.QueryValueEx(sid_key, "ProfileImagePath")
                            self._add_user_dir(store, value, require_exists=False)
                        except Exception:
                            continue
            except Exception as e:
                self.log_signal.emit(
                    f"사용자 프로필 레지스트리 탐색 건너뜀: {safe_err_msg(e)}"
                )

    def _collect_user_dirs(self):
        """숨김 프로필을 포함해 C:\\Users 기반 사용자 경로를 최대한 수집합니다."""
        store = {}
        self._add_user_dir(store, os.getenv("USERPROFILE"), require_exists=False)
        self._collect_registry_profiles(store)

        users_root = self._safe_path(os.path.expandvars(r"%SystemDrive%\Users"))
        if not users_root:
            users_root = Path(r"C:\Users")
        try:
            if self._win_path_exists(users_root):
                with os.scandir(str(users_root)) as entries:
                    for entry in entries:
                        self._ensure_not_stopped()
                        try:
                            if entry.is_dir(follow_symlinks=False):
                                self._add_user_dir(
                                    store,
                                    Path(entry.path),
                                    require_exists=False
                                )
                        except Exception:
                            continue
        except Exception as e:
            self.log_signal.emit(
                f"C:\\Users 목록 접근 불가 - 레지스트리 경로로 계속 진행: {safe_err_msg(e)}"
            )

        user_dirs = sorted(store.values(), key=lambda p: self._path_key(p))
        self.log_signal.emit(f"사용자 프로필 탐색 완료: {len(user_dirs)}개")
        return user_dirs

    def _add_existing_dir(self, store, path):
        path = self._safe_path(path)
        if not path:
            return
        try:
            if self._win_path_exists(path):
                store[self._path_key(path)] = path
        except Exception:
            pass

    def _record_failure(self, path, reason=None):
        path_text = str(path)
        if path_text not in self.failed_paths:
            self.failed_paths.append(path_text)
        if reason:
            self.log_signal.emit(f"삭제 실패: {path_text} ({reason})")
        else:
            self.log_signal.emit(f"삭제 실패: {path_text}")

    def _clear_attributes(self, path):
        if os.name != "nt":
            return
        try:
            kernel32 = ctypes.windll.kernel32
            get_attrs = kernel32.GetFileAttributesW
            get_attrs.argtypes = [ctypes.c_wchar_p]
            get_attrs.restype = ctypes.c_uint32
            set_attrs = kernel32.SetFileAttributesW
            set_attrs.argtypes = [ctypes.c_wchar_p, ctypes.c_uint32]
            set_attrs.restype = ctypes.c_int

            attrs = get_attrs(str(path))
            if attrs == self.INVALID_FILE_ATTRIBUTES:
                return
            new_attrs = attrs & ~(
                self.FILE_ATTRIBUTE_READONLY |
                self.FILE_ATTRIBUTE_HIDDEN |
                self.FILE_ATTRIBUTE_SYSTEM
            )
            if new_attrs == 0:
                new_attrs = self.FILE_ATTRIBUTE_NORMAL
            set_attrs(str(path), new_attrs)
        except Exception:
            pass

    def _remove_file_once(self, path):
        self._ensure_not_stopped()
        if self._is_protected_path(path):
            return True, None
        self._clear_attributes(path)
        try:
            os.unlink(str(path))
            self.deleted_items += 1
            return True, None
        except Exception as e:
            return False, safe_err_msg(e)

    def _remove_path_once(self, path):
        """중지 요청을 확인하며 파일 또는 폴더를 한 번 삭제 시도합니다."""
        path = self._safe_path(path)
        if not path or not self._win_path_exists(path):
            return True, []
        if self._is_protected_path(path):
            return True, []

        failures = []
        try:
            if os.path.islink(str(path)) or os.path.isfile(str(path)):
                ok, reason = self._remove_file_once(path)
                if not ok:
                    failures.append((str(path), reason))
                return ok, failures
        except Exception:
            pass

        def on_walk_error(err):
            failures.append((getattr(err, "filename", str(path)), safe_err_msg(err)))

        try:
            for root, dirs, files in os.walk(
                str(path),
                topdown=False,
                onerror=on_walk_error,
                followlinks=False
            ):
                self._ensure_not_stopped()
                root_path = Path(root)

                for filename in files:
                    self._ensure_not_stopped()
                    file_path = root_path / filename
                    ok, reason = self._remove_file_once(file_path)
                    if not ok:
                        failures.append((str(file_path), reason))

                for dirname in dirs:
                    self._ensure_not_stopped()
                    dir_path = root_path / dirname
                    try:
                        if os.path.islink(str(dir_path)):
                            ok, reason = self._remove_file_once(dir_path)
                            if not ok:
                                failures.append((str(dir_path), reason))
                            continue
                    except Exception:
                        pass
                    self._clear_attributes(dir_path)
                    try:
                        os.rmdir(str(dir_path))
                        self.deleted_items += 1
                    except Exception as e:
                        failures.append((str(dir_path), safe_err_msg(e)))
        except DiskCleanupCancelled:
            raise
        except Exception as e:
            failures.append((str(path), safe_err_msg(e)))

        self._ensure_not_stopped()
        self._clear_attributes(path)
        try:
            os.rmdir(str(path))
            self.deleted_items += 1
        except Exception as e:
            failures.append((str(path), safe_err_msg(e)))

        return not self._win_path_exists(path), failures

    def _run_cancellable_command(self, args, timeout=90):
        if os.name != "nt":
            return -1
        self._ensure_not_stopped()
        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        try:
            proc = subprocess.Popen(
                args,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                stdin=subprocess.DEVNULL,
                creationflags=creationflags
            )
        except Exception as e:
            self.log_signal.emit(f"권한 보강 명령 실행 실패: {safe_err_msg(e)}")
            return -1

        started = time.time()
        while proc.poll() is None:
            if self._stop_pending():
                try:
                    proc.terminate()
                    proc.wait(timeout=3)
                except Exception:
                    try:
                        proc.kill()
                    except Exception:
                        pass
                raise DiskCleanupCancelled()
            if time.time() - started > timeout:
                try:
                    proc.kill()
                except Exception:
                    pass
                self.log_signal.emit(f"권한 보강 명령 시간 초과: {args[0]}")
                return -2
            time.sleep(0.1)

        return proc.returncode

    def _prepare_forced_target_access(self, path):
        """Adobe/Melon 대상 폴더에 한해서 속성·소유권·ACL을 보강합니다."""
        if os.name != "nt":
            return
        self._ensure_not_stopped()
        path = self._safe_path(path)
        if not path:
            return

        wildcard = str(path / "*")
        self._run_cancellable_command(
            ["attrib", "-R", "-H", "-S", wildcard, "/S", "/D"],
            timeout=45
        )
        self._run_cancellable_command(
            ["takeown", "/F", str(path), "/A", "/R", "/D", "Y"],
            timeout=90
        )
        self._run_cancellable_command(
            [
                "icacls", str(path), "/grant:r",
                "*S-1-5-32-544:(OI)(CI)F", "/T", "/C", "/Q"
            ],
            timeout=90
        )

    def _schedule_delete_on_reboot(self, path):
        if self._is_protected_path(path):
            return False
        if os.name != "nt":
            return False
        try:
            move_file_ex = ctypes.windll.kernel32.MoveFileExW
            move_file_ex.argtypes = [
                ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_uint32
            ]
            move_file_ex.restype = ctypes.c_int
            ok = move_file_ex(
                str(path), None, self.MOVEFILE_DELAY_UNTIL_REBOOT
            )
            if ok:
                path_text = str(path)
                if path_text not in self.pending_reboot_paths:
                    self.pending_reboot_paths.append(path_text)
                return True
        except Exception:
            pass
        return False

    def _schedule_tree_for_reboot(self, path):
        """잠긴 대상 파일을 아래에서 위 순서로 재부팅 삭제 예약합니다."""
        self._ensure_not_stopped()
        scheduled = 0
        path = self._safe_path(path)
        if not path:
            return 0
        if self._is_protected_path(path):
            return 0

        try:
            if os.path.isfile(str(path)) or os.path.islink(str(path)):
                return 1 if self._schedule_delete_on_reboot(path) else 0
        except Exception:
            pass

        try:
            for root, dirs, files in os.walk(
                str(path), topdown=False, followlinks=False
            ):
                self._ensure_not_stopped()
                root_path = Path(root)
                for filename in files:
                    if self._schedule_delete_on_reboot(root_path / filename):
                        scheduled += 1
                for dirname in dirs:
                    if self._schedule_delete_on_reboot(root_path / dirname):
                        scheduled += 1
        except DiskCleanupCancelled:
            raise
        except Exception:
            pass

        if self._schedule_delete_on_reboot(path):
            scheduled += 1
        return scheduled

    def delete_path(self, path, name, recreate=True):
        """일반 임시 파일 경로를 삭제합니다. 권한 강제 변경은 하지 않습니다."""
        self._ensure_not_stopped()
        path = self._safe_path(path)
        if not path or not self._win_path_exists(path):
            return 0
        if self._skip_protected_path(path, name):
            return 0

        self.log_signal.emit(f"청소 중: {name}...")
        success, failures = self._remove_path_once(path)
        if success:
            if recreate and not self._win_path_exists(path):
                try:
                    path.mkdir(parents=True, exist_ok=True)
                except Exception:
                    pass
            return 1

        for failed_path, reason in failures[:5]:
            self._record_failure(failed_path, reason)
        if len(failures) > 5:
            self.log_signal.emit(f"추가 삭제 실패 {len(failures) - 5}건")
        return 0

    def delete_forced_app_folder(self, path, label):
        """모든 사용자 Local/LocalLow의 Adobe/Melon 폴더를 강하게 정리합니다."""
        self._ensure_not_stopped()
        path = self._safe_path(path)
        if not path or not self._win_path_exists(path):
            return "NOT_FOUND"
        if self._skip_protected_path(path, label):
            return "PROTECTED"

        self.forced_target_count += 1
        self.log_signal.emit(f"필수 삭제 대상: {label} ({path})")

        success, _ = self._remove_path_once(path)
        if success:
            self.forced_deleted_count += 1
            self.log_signal.emit(f"필수 삭제 완료: {path}")
            return "DELETED"

        self.log_signal.emit("접근 권한 보강 후 다시 삭제합니다...")
        self._prepare_forced_target_access(path)
        success, failures = self._remove_path_once(path)
        if success:
            self.forced_deleted_count += 1
            self.log_signal.emit(f"필수 삭제 완료: {path}")
            return "DELETED"

        scheduled = self._schedule_tree_for_reboot(path)
        if scheduled > 0:
            self.forced_reboot_count += 1
            self.log_signal.emit(
                f"현재 사용 중인 파일이 있어 재부팅 후 삭제 예약: {path} ({scheduled}개 항목)"
            )
            return "REBOOT"

        reason = failures[0][1] if failures else "접근 거부 또는 사용 중인 파일"
        self._record_failure(path, reason)
        return "FAILED"

    def _empty_directory_contents(self, directory, label):
        self._ensure_not_stopped()
        directory = self._safe_path(directory)
        if not directory or not self._win_path_exists(directory):
            return
        self.log_signal.emit(f">> 폴더 비우기: {directory}")
        try:
            with os.scandir(str(directory)) as entries:
                for entry in entries:
                    self._ensure_not_stopped()
                    entry_path = Path(entry.path)
                    if self._skip_protected_path(entry_path, f"{label}\\{entry.name}"):
                        continue
                    self.delete_path(
                        entry_path,
                        f"{label}\\{entry.name}",
                        recreate=False
                    )
        except DiskCleanupCancelled:
            raise
        except Exception as e:
            self._record_failure(directory, safe_err_msg(e))

    def _run_cleanup(self):
        self.log_signal.emit("=== 디스크 정리를 시작합니다 ===")
        self.log_signal.emit("숨김 폴더를 포함한 모든 사용자 프로필을 확인합니다.")
        self.log_signal.emit("현재 실행 중인 프로그램 리소스는 삭제 대상에서 안전 제외합니다.")

        user_dirs = self._collect_user_dirs()

        # 표준 Temp 경로만 대상으로 하여 불필요한 전체 AppData 재귀 탐색을 피합니다.
        temp_paths = {}
        for base in [
            os.getenv("TEMP"),
            os.getenv("TMP"),
            r"C:\Windows\Temp",
            r"C:\ProgramData\Temp"
        ]:
            self._add_existing_dir(temp_paths, base)

        for user_dir in user_dirs:
            self._ensure_not_stopped()
            appdata = user_dir / "AppData"
            for temp_path in [
                appdata / "Local" / "Temp",
                appdata / "LocalLow" / "Temp",
                appdata / "Roaming" / "Temp"
            ]:
                self._add_existing_dir(temp_paths, temp_path)

        for temp in sorted(temp_paths.values(), key=lambda p: self._path_key(p)):
            self._empty_directory_contents(temp, "Temp")
        self.log_signal.emit(f"Temp 폴더 탐색/정리 완료: {len(temp_paths)}개")

        # 안전하게 지워도 되는 제한된 시스템 캐시만 정리합니다.
        safe_system_paths = [
            (Path(r"C:\Windows\SoftwareDistribution\Download"), "Windows 업데이트 다운로드 캐시"),
            (Path(r"C:\Windows\Downloaded Program Files"), "Windows 다운로드된 프로그램 파일"),
            (Path(r"C:\ProgramData\Microsoft\Windows\WER"), "Windows 오류 보고서")
        ]
        for path, label in safe_system_paths:
            self._empty_directory_contents(path, label)

        # WinSxS, Package Cache, Windows Logs는 직접 삭제하면 복구/업데이트에 문제가 생길 수 있어 제외합니다.
        self.log_signal.emit(
            "안전 제외: WinSxS, Package Cache, Windows Logs는 직접 삭제하지 않습니다."
        )

        # 모든 사용자 AppData\Local 및 LocalLow의 Adobe/Melon 폴더를 직접 대상으로 합니다.
        forced_targets = {}
        for user_dir in user_dirs:
            self._ensure_not_stopped()
            appdata = user_dir / "AppData"
            for area_name in ("Local", "LocalLow"):
                for folder_name in ("Adobe", "Melon"):
                    target_path = appdata / area_name / folder_name
                    forced_targets[self._path_key(target_path)] = (
                        target_path,
                        f"{area_name}\\{folder_name}"
                    )

        # 현재 계정 환경 변수 경로도 별도로 보강합니다.
        local_appdata = self._safe_path(os.getenv("LOCALAPPDATA"))
        if local_appdata:
            for folder_name in ("Adobe", "Melon"):
                target_path = local_appdata / folder_name
                forced_targets[self._path_key(target_path)] = (
                    target_path,
                    f"Local\\{folder_name}"
                )
                local_low_target = local_appdata.parent / "LocalLow" / folder_name
                forced_targets[self._path_key(local_low_target)] = (
                    local_low_target,
                    f"LocalLow\\{folder_name}"
                )

        for path, label in sorted(
            forced_targets.values(), key=lambda item: self._path_key(item[0])
        ):
            self.delete_forced_app_folder(path, label)

        self.log_signal.emit(
            "Adobe/Melon 처리 결과: "
            f"발견 {self.forced_target_count}개, "
            f"즉시 삭제 {self.forced_deleted_count}개, "
            f"재부팅 삭제 예약 {self.forced_reboot_count}개"
        )

        # 현재 사용자 기준 일반 앱 캐시
        app_caches = []
        appdata = self._safe_path(os.getenv("APPDATA"))
        if local_appdata:
            app_caches.extend([
                (local_appdata / "Discord" / "Cache", "Discord 캐시"),
                (local_appdata / "Spotify" / "Data", "Spotify 캐시")
            ])
        if appdata:
            app_caches.append(
                (appdata / "Adobe" / "Common" / "Media Cache Files", "Adobe 미디어 캐시")
            )

        for path, name in app_caches:
            self._ensure_not_stopped()
            if self._win_path_exists(path):
                self.delete_path(path, name, recreate=True)

        self._ensure_not_stopped()
        self.log_signal.emit("휴지통 비우기 시도...")
        try:
            ctypes.windll.shell32.SHEmptyRecycleBinW(None, None, 7)
            self.log_signal.emit("휴지통 비우기 완료")
        except Exception as e:
            self.log_signal.emit(f"휴지통 비우기 실패: {safe_err_msg(e)}")

    def run(self):
        write_debug("Disk Cleanup Started", force=True)
        status = "SUCCESS"
        message = ""
        try:
            self._run_cleanup()
            if self.failed_paths:
                status = "WARNING"
                message = (
                    "디스크 정리가 완료되었지만 일부 항목을 삭제하지 못했습니다.\n\n"
                    f"삭제 처리 항목: {self.deleted_items}개\n"
                    f"삭제 실패 경로: {len(self.failed_paths)}개\n"
                    f"재부팅 삭제 예약: {len(self.pending_reboot_paths)}개\n\n"
                    "자세한 내용은 진행 로그를 확인하세요."
                )
            elif self.pending_reboot_paths:
                status = "WARNING"
                message = (
                    "디스크 정리는 완료되었습니다.\n\n"
                    f"삭제 처리 항목: {self.deleted_items}개\n"
                    f"재부팅 후 삭제 예약: {len(self.pending_reboot_paths)}개\n\n"
                    "Adobe 또는 Melon에서 사용 중이던 파일은 Windows 재부팅 후 삭제됩니다."
                )
            else:
                message = (
                    "디스크 정리가 완료되었습니다.\n\n"
                    f"삭제 처리 항목: {self.deleted_items}개\n"
                    f"Adobe/Melon 즉시 삭제 폴더: {self.forced_deleted_count}개"
                )
        except DiskCleanupCancelled:
            status = "CANCELLED"
            message = (
                "사용자 요청으로 디스크 정리를 중지했습니다.\n\n"
                f"중지 전 삭제 처리 항목: {self.deleted_items}개\n"
                "이미 삭제된 파일은 복원되지 않습니다."
            )
            self.log_signal.emit("=== 사용자 요청으로 정리를 중지했습니다 ===")
        except Exception as e:
            status = "ERROR"
            err_msg = safe_err_msg(e)
            message = f"디스크 정리 중 오류가 발생했습니다.\n\n{err_msg}"
            self.log_signal.emit(f"작업 오류: {err_msg}")
            write_debug(f"Disk Cleanup Error: {err_msg}", force=True)
        finally:
            write_debug(
                "Disk Cleanup Finished: "
                f"status={status}, deleted={self.deleted_items}, "
                f"failed={len(self.failed_paths)}, "
                f"pending_reboot={len(self.pending_reboot_paths)}, "
                f"protected_skipped={self.protected_skip_count}",
                force=True
            )
            self.finished_signal.emit(message, status)
class ProductCleanupWorker(QThread):
    """PI_MASTER와 PI_1의 SEQ 중복을 한 트랜잭션으로 정리합니다."""

    log_signal = pyqtSignal(str)
    finished_signal = pyqtSignal(str, str)  # message, type

    # SQL 식별자는 파라미터 바인딩이 불가능하므로 허용 테이블을 코드에 고정합니다.
    TARGET_TABLES = (
        ("PI_MASTER", "상품(PI_MASTER)"),
        ("PI_1", "대분류(PI_1)"),
    )

    def _cleanup_table(self, cur, table_name, display_name):
        """한 테이블의 중복 SEQ를 분리하고 커밋 전 재검증합니다."""
        if table_name not in {item[0] for item in self.TARGET_TABLES}:
            raise ValueError(f"허용되지 않은 정리 대상입니다: {table_name}")

        check_sql = (
            f"SELECT SEQ, COUNT(*) FROM {table_name} "
            "GROUP BY SEQ HAVING COUNT(*) > 1"
        )

        try:
            cur.execute(check_sql)
            duplicates = cur.fetchall()
        except Exception as e:
            raise Exception(
                f"{display_name}의 SEQ 구조를 확인하지 못했습니다: {safe_err_msg(e)}"
            )

        if not duplicates:
            self.log_signal.emit(f"[{display_name}] 중복된 SEQ가 없습니다.")
            return 0, 0

        self.log_signal.emit(
            f"[{display_name}] 중복 SEQ {len(duplicates)}개 그룹 발견."
        )

        try:
            cur.execute(f"SELECT MAX(CAST(SEQ AS INTEGER)) FROM {table_name}")
            max_seq_row = cur.fetchone()
            max_seq = (
                int(max_seq_row[0])
                if max_seq_row and max_seq_row[0] is not None
                else 0
            )
        except Exception:
            self.log_signal.emit(
                f"[{display_name}] SEQ 정수 변환 실패, "
                "안전하게 9000000번대부터 탐색합니다."
            )
            max_seq = 9000000

        next_seq = max_seq + 1
        fixed_count = 0

        def reserve_unused_seq(candidate):
            while True:
                value = str(candidate)
                cur.execute(
                    f"SELECT COUNT(*) FROM {table_name} WHERE SEQ = ?",
                    (value,),
                )
                row = cur.fetchone()
                if not row or int(row[0]) == 0:
                    return value, candidate + 1
                candidate += 1

        for seq_val, count in duplicates:
            duplicate_count = int(count)
            seq_text = manual_decode(seq_val)
            self.log_signal.emit(
                f"[{display_name}] SEQ '{seq_text}' 중복 처리 중... "
                f"({duplicate_count}건)"
            )

            for _ in range(duplicate_count - 1):
                new_seq_str, next_seq = reserve_unused_seq(next_seq)

                # NULL은 '=' 비교가 불가능하므로 별도 조건으로 정확히 1행만 수정합니다.
                if seq_val is None:
                    update_sql = (
                        f"UPDATE {table_name} SET SEQ = ? WHERE RDB$DB_KEY = ("
                        f" SELECT FIRST 1 RDB$DB_KEY FROM {table_name} "
                        "WHERE SEQ IS NULL)"
                    )
                    params = (new_seq_str,)
                else:
                    update_sql = (
                        f"UPDATE {table_name} SET SEQ = ? WHERE RDB$DB_KEY = ("
                        f" SELECT FIRST 1 RDB$DB_KEY FROM {table_name} WHERE SEQ = ?)"
                    )
                    params = (new_seq_str, seq_val)

                cur.execute(update_sql, params)
                if cur.rowcount == 0:
                    raise Exception(
                        f"{display_name}의 SEQ '{seq_text}' 중복 행을 "
                        "수정하지 못했습니다."
                    )

                self.log_signal.emit(
                    f"[{display_name}] -> 새 SEQ '{new_seq_str}'로 변경"
                )
                fixed_count += 1

        # 각 테이블을 처리한 직후 중복이 남았는지 다시 확인합니다.
        cur.execute(check_sql)
        remaining = cur.fetchall()
        if remaining:
            raise Exception(
                f"{display_name} 정리 후에도 중복 SEQ "
                f"{len(remaining)}개 그룹이 남아 있습니다."
            )

        return fixed_count, len(duplicates)

    def run(self):
        write_debug("Product Cleanup Started (PI_MASTER + PI_1)", force=True)
        self.log_signal.emit(
            "=== 상품코드 정리(PI_MASTER / PI_1 SEQ 중복 해결) 시작 ==="
        )

        con, cur = get_safe_db_connection()
        if not con:
            self.finished_signal.emit(get_db_connection_failure_message(), "ERROR")
            return

        try:
            result_counts = {}
            total_fixed = 0

            # 두 테이블을 같은 연결·같은 트랜잭션에서 처리합니다.
            for table_name, display_name in self.TARGET_TABLES:
                fixed_count, group_count = self._cleanup_table(
                    cur, table_name, display_name
                )
                result_counts[table_name] = (fixed_count, group_count)
                total_fixed += fixed_count

            # 두 테이블 모두 검증을 통과한 뒤에만 한 번 커밋합니다.
            con.commit()

            master_fixed = result_counts["PI_MASTER"][0]
            pi1_fixed = result_counts["PI_1"][0]
            write_debug(
                "Product Cleanup Done. "
                f"PI_MASTER={master_fixed}, PI_1={pi1_fixed}, Total={total_fixed}",
                force=True,
            )

            if total_fixed == 0:
                message = (
                    "PI_MASTER와 PI_1 모두 중복된 SEQ가 없습니다.\n"
                    "데이터가 정상입니다."
                )
            else:
                message = (
                    f"PI_MASTER: {master_fixed}개 정리\n"
                    f"PI_1: {pi1_fixed}개 정리\n\n"
                    f"총 {total_fixed}개의 중복 항목이 정리되었습니다."
                )

            self.finished_signal.emit(message, "SUCCESS")

        except Exception as e:
            try:
                con.rollback()
            except Exception:
                pass

            err_msg = safe_err_msg(e)
            write_debug(f"Product Cleanup Error: {err_msg}", force=True)
            self.log_signal.emit(f"오류 발생: {err_msg}")
            self.finished_signal.emit(
                "상품코드 정리 중 오류가 발생하여 "
                f"PI_MASTER와 PI_1 변경을 모두 취소했습니다.\n\n{err_msg}",
                "ERROR",
            )
        finally:
            try:
                con.close()
            except Exception:
                pass

class DeviceLinkRecoveryWorker(QThread):
    """PI_MASTER 상품과 SS_DEVICE_LINK를 동기화하고 PRODCD 중복을 1건으로 정리합니다."""

    log_signal = pyqtSignal(str)
    finished_signal = pyqtSignal(str, str)  # message, type

    def run(self):
        write_debug("Device Link Recovery Started", force=True)
        self.log_signal.emit("상품별인쇄설정 누락복구를 시작합니다.")

        con, cur = get_safe_db_connection()
        if not con:
            msg = get_db_connection_failure_message()
            write_debug(f"Device Link Recovery Failed: {msg}", force=True)
            self.finished_signal.emit(msg, "ERROR")
            return

        try:
            # NOT IN 서브쿼리에 NULL이 포함되면 누락 검사가 무효가 될 수 있으므로
            # NOT EXISTS와 DISTINCT를 사용해 안전하게 신규 대상만 생성합니다.
            missing_count_sql = """
                SELECT COUNT(DISTINCT P.PROD_CD)
                  FROM PI_MASTER P
                 WHERE P.PROD_CD IS NOT NULL
                   AND NOT EXISTS (
                       SELECT 1
                         FROM SS_DEVICE_LINK S
                        WHERE S.PRODCD = P.PROD_CD
                   )
            """
            cur.execute(missing_count_sql)
            row = cur.fetchone()
            missing_count = int(row[0]) if row and row[0] is not None else 0

            if missing_count > 0:
                self.log_signal.emit(f"누락 상품 {missing_count}건을 생성합니다.")
                insert_sql = """
                    INSERT INTO SS_DEVICE_LINK (PRODCD, SEND_YN)
                    SELECT DISTINCT P.PROD_CD, 'N'
                      FROM PI_MASTER P
                     WHERE P.PROD_CD IS NOT NULL
                       AND NOT EXISTS (
                           SELECT 1
                             FROM SS_DEVICE_LINK S
                            WHERE S.PRODCD = P.PROD_CD
                       )
                """
                cur.execute(insert_sql)
            else:
                self.log_signal.emit("새로 생성할 누락 상품이 없습니다.")

            duplicate_check_sql = """
                SELECT PRODCD, COUNT(*)
                  FROM SS_DEVICE_LINK
                 WHERE PRODCD IS NOT NULL
                 GROUP BY PRODCD
                HAVING COUNT(*) > 1
            """
            cur.execute(duplicate_check_sql)
            duplicate_rows = cur.fetchall()
            duplicate_group_count = len(duplicate_rows)
            duplicate_delete_count = sum(max(0, int(row[1]) - 1) for row in duplicate_rows)

            if duplicate_group_count > 0:
                self.log_signal.emit(
                    f"중복 상품 {duplicate_group_count}개 그룹, "
                    f"초과 데이터 {duplicate_delete_count}건을 정리합니다."
                )

                # Firebird PSQL의 DELETE ORDER BY 호환성에 의존하지 않고,
                # LINK_CD가 큰 최신 중복부터 RDB$DB_KEY로 삭제해 가장 오래된 1건을 남깁니다.
                deleted_count = 0
                for prod_cd, _count_value in duplicate_rows:
                    cur.execute(
                        "SELECT RDB$DB_KEY FROM SS_DEVICE_LINK "
                        "WHERE PRODCD = ? ORDER BY LINK_CD DESC",
                        (prod_cd,)
                    )
                    row_keys = [row[0] for row in cur.fetchall()]
                    for row_key in row_keys[:-1]:
                        cur.execute(
                            "DELETE FROM SS_DEVICE_LINK WHERE RDB$DB_KEY = ?",
                            (row_key,)
                        )
                        if cur.rowcount == 0:
                            raise Exception(
                                f"중복 인쇄설정 삭제에 실패했습니다: {manual_decode(prod_cd)}"
                            )
                        deleted_count += 1

                if deleted_count != duplicate_delete_count:
                    raise Exception(
                        f"중복 삭제 건수 검증 실패: 예상 {duplicate_delete_count}건, 실제 {deleted_count}건"
                    )
            else:
                self.log_signal.emit("중복된 상품별 인쇄설정이 없습니다.")

            # 커밋 전에 한 번 더 검증해 일부 중복이 남으면 전체 롤백합니다.
            cur.execute(duplicate_check_sql)
            remaining_duplicates = cur.fetchall()
            if remaining_duplicates:
                raise Exception(
                    f"중복 정리 후에도 {len(remaining_duplicates)}개 상품의 중복이 남아 있습니다."
                )

            con.commit()

            result_msg = (
                "상품별인쇄설정 누락복구가 완료되었습니다.\n\n"
                f"신규 생성: {missing_count}건\n"
                f"중복 삭제: {duplicate_delete_count}건"
            )
            write_debug(
                f"Device Link Recovery Success: inserted={missing_count}, "
                f"duplicates_removed={duplicate_delete_count}",
                force=True
            )
            self.finished_signal.emit(result_msg, "SUCCESS")

        except Exception as e:
            try:
                con.rollback()
            except:
                pass

            err_msg = safe_err_msg(e)
            write_debug(f"Device Link Recovery Error: {err_msg}", force=True)
            self.finished_signal.emit(
                f"상품별인쇄설정 누락복구 중 오류가 발생하여 전체 작업을 취소했습니다.\n\n{err_msg}",
                "ERROR"
            )
        finally:
            try:
                con.close()
            except:
                pass


class OptionFileUpdateWorker(QThread):
    """옵션 복구 직전에 온라인 파일 비교/검증을 UI 멈춤 없이 수행합니다."""
    log_signal = pyqtSignal(str)
    finished_signal = pyqtSignal(str, object, str, object)

    def __init__(self, update_url, local_path, fallback_path):
        super().__init__()
        self.update_url = update_url
        self.local_path = local_path
        self.fallback_path = fallback_path

    def run(self):
        self.log_signal.emit("온라인 옵션설정 변경 여부를 확인합니다.")
        write_debug(f"SS_OPTION online check started: {self.update_url}", force=True)
        status, lines, message, details = update_ss_option_from_web(
            self.update_url,
            self.local_path,
            self.fallback_path,
        )
        self.log_signal.emit(message.replace("\n", " / "))

        # remote_data 전체가 로그에 기록되지 않도록 크기만 남깁니다.
        debug_details = dict(details) if isinstance(details, dict) else details
        if isinstance(debug_details, dict) and "remote_data" in debug_details:
            remote_size = len(debug_details.get("remote_data") or b"")
            debug_details["remote_data"] = f"<{remote_size} bytes>"
        write_debug(
            f"SS_OPTION online check result: status={status}, details={debug_details}",
            force=True,
        )
        self.finished_signal.emit(status, lines, message, details)


class OptionRecoveryWorker(QThread):
    log_signal = pyqtSignal(str)
    finished_signal = pyqtSignal(str)
    def __init__(self, script_lines):
        super().__init__()
        self.script_lines = script_lines
    def run(self):
        write_debug("Option Recovery Started", force=True)
        self.log_signal.emit("=== 옵션 복구 작업을 시작합니다 (Upsert Mode) ===")
        try:
            statements = parse_valid_ss_option_statements("".join(self.script_lines))
        except Exception as error:
            message = option_setting_display_error(error)
            self.log_signal.emit(f"옵션 SQL 검증 실패: {message}")
            self.finished_signal.emit(f"FAIL:{message}")
            return
        con, cur = get_safe_db_connection()
        if not con:
            self.finished_signal.emit("FAIL:" + get_db_connection_failure_message())
            return
        try:
            write_debug("Thread: Backing up SS_OPTION_POS...")
            cur.execute("SELECT * FROM SS_OPTION_POS")
            col_names = [desc[0].strip().upper() for desc in cur.description]
            fixed_keys = ['SET_GB_CD', 'SET_CD', 'POS_NO']
            keys = [k for k in fixed_keys if k in col_names]
            if not keys:
                keys = col_names[:2]
            if not keys:
                raise ValueError("기존 옵션 설정의 식별 열을 확인할 수 없습니다.")
            backup_rows = cur.fetchall()
            self.log_signal.emit(f"백업 완료: {len(backup_rows)} 건")
            self.log_signal.emit("테이블 초기화 중...")
            cur.execute("DELETE FROM SS_OPTION")
            cur.execute("DELETE FROM SS_OPTION_POS")
            self.log_signal.emit("기본 옵션 데이터 복원 중...")
            def convert_sql(sql_txt):
                try: return sql_txt.encode('cp949').decode('cp1252')
                except: return sql_txt
            for count, statement in enumerate(statements, 1):
                cur.execute(convert_sql(statement))
                if count % 20 == 0:
                    self.log_signal.emit(f"기본 옵션 복원 진행 중... {count}개 명령 실행")
            self.log_signal.emit(f"기본 옵션 복원 완료: {len(statements)}개 명령 실행")
            self.log_signal.emit("사용자 설정값 덮어쓰기 (UPDATE OR INSERT)...")
            cols_str = ", ".join(col_names)
            placeholders = ", ".join(["?"] * len(col_names))
            matching_str = ", ".join(keys)
            upsert_sql = f"UPDATE OR INSERT INTO SS_OPTION_POS ({cols_str}) VALUES ({placeholders}) MATCHING ({matching_str})"
            count = 0
            for row in backup_rows:
                row_dict = dict(zip(col_names, row))
                params = []
                for col in col_names:
                    val = row_dict[col]
                    if isinstance(val, str):
                        try: val = val.encode('cp949').decode('cp1252')
                        except: pass
                    params.append(val)
                cur.execute(upsert_sql, params)
                count += 1
            ensure_ss_option_pos_002_y(cur, self.log_signal.emit, force=False)
            con.commit()
            self.log_signal.emit(f"설정값 복원 완료: {count} 건")
            write_debug("Option Recovery Success", force=True)
            self.finished_signal.emit("SUCCESS")
        except Exception as e:
            try:
                con.rollback()
            except Exception:
                pass
            err_msg = safe_err_msg(e)
            write_debug(f"Option Recovery Error: {err_msg}", force=True)
            self.log_signal.emit(f"오류 발생: {err_msg}")
            self.finished_signal.emit(f"FAIL:{err_msg}")
        finally:
            try:
                con.close()
            except Exception:
                pass

# [Firebird Manager Worker - LOGGING & LOGIC FIXED]
class FirebirdManagerWorker(QThread):
    last_status_snapshot = {}
    log_signal = pyqtSignal(str)
    finished_signal = pyqtSignal(str, str)
    status_signal = pyqtSignal(dict) 

    def __init__(self, task_type, gfix_path=None, gbak_path=None):
        super().__init__()
        self.task_type = task_type 
        self.gfix_path = gfix_path
        self.gbak_path = gbak_path
        self.db_target = "MPOS_SVR" 
        self.backup_dir = r"C:\MPOS_restore"
        self.db_file_guess = r"C:\MPOS\Data\MPOS_SVR.FDB"
        self.db_user = "SYSDBA"
        self.db_password = "masterkey"
        self.services = ["FirebirdServerDefaultInstance", "FirebirdGuardianDefaultInstance"]
        self.processes = ["fbserver.exe", "fbguard.exe"]
        # self.last_status = {}

    def run_cmd(self, cmd):
        try:
            # write_debug(f"RunCmd: {cmd}") # 너무 시끄러움, 제거
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding='cp949', errors='replace')
            # 에러가 발생했을 때만 파일에 기록
            if result.returncode != 0:
                safe_cmd = re.sub(r"(?i)(-password\s+)\S+", r"\1******", cmd)
                write_debug(f"RunCmd Fail ({result.returncode}): {safe_cmd}\nSTDERR: {result.stderr}", force=True)
            return result.returncode, result.stdout, result.stderr
        except Exception as e:
            write_debug(f"RunCmd Exception: {e}", force=True)
            return 1, "", str(e)
    
    # [LOG FIX] 실시간 CMD 출력은 UI에만 뿌리고, 파일엔 결과만 기록
    def run_cmd_realtime(self, cmd):
        output_buffer = []
        try:
            safe_cmd = re.sub(r"(?i)(-password\s+)\S+", r"\1******", cmd)
            write_debug(f"Exec: {safe_cmd}")

            # gfix/gbak 실행 시 Firebird bin 폴더를 작업 폴더로 지정
            # onefile EXE 환경에서 DLL/message/auth 관련 문제가 줄어듭니다.
            fb_bin = None
            try:
                if self.gfix_path:
                    fb_bin = os.path.dirname(self.gfix_path)
                elif self.gbak_path:
                    fb_bin = os.path.dirname(self.gbak_path)
            except:
                fb_bin = None

            env = os.environ.copy()

            if fb_bin and os.path.isdir(fb_bin):
                env["PATH"] = fb_bin + os.pathsep + env.get("PATH", "")
                try:
                    env["FIREBIRD"] = os.path.dirname(fb_bin)
                except:
                    pass

            process = subprocess.Popen(
                cmd,
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding='cp949',
                errors='replace',
                cwd=fb_bin if fb_bin and os.path.isdir(fb_bin) else None,
                env=env
            )
            
            while True:
                line = process.stdout.readline()
                if not line and process.poll() is not None:
                    break
                if line:
                    stripped = line.strip()
                    self.log_signal.emit(stripped)
                    output_buffer.append(stripped)
            
            rc = process.poll()
            full_log = "\n".join(output_buffer)
            
            if rc != 0 or "error" in full_log.lower() or "fail" in full_log.lower() or "unknown isc" in full_log.lower():
                write_debug(f"CMD Error Output:\n{full_log}", force=True)
                
            return rc, full_log

        except Exception as e:
            write_debug(f"RunCmdRealtime Error: {e}", force=True)
            return 1, str(e)

    def get_service_status(self, service_name):
        """
        sc query 문자열 파싱 대신 Windows Service API로 서비스 상태를 확인합니다.
        한국어/영문 Windows 출력 차이 때문에 상태가 잘못 보이는 문제를 줄입니다.
        """
        try:
            SERVICE_QUERY_STATUS = 0x0004
            SC_MANAGER_CONNECT = 0x0001
            SERVICE_RUNNING = 0x00000004

            class SERVICE_STATUS_PROCESS(ctypes.Structure):
                _fields_ = [
                    ("dwServiceType", ctypes.c_ulong),
                    ("dwCurrentState", ctypes.c_ulong),
                    ("dwControlsAccepted", ctypes.c_ulong),
                    ("dwWin32ExitCode", ctypes.c_ulong),
                    ("dwServiceSpecificExitCode", ctypes.c_ulong),
                    ("dwCheckPoint", ctypes.c_ulong),
                    ("dwWaitHint", ctypes.c_ulong),
                    ("dwProcessId", ctypes.c_ulong),
                    ("dwServiceFlags", ctypes.c_ulong),
                ]

            advapi32 = ctypes.windll.advapi32
            advapi32.OpenSCManagerW.restype = ctypes.c_void_p
            advapi32.OpenServiceW.restype = ctypes.c_void_p
            advapi32.QueryServiceStatusEx.restype = ctypes.c_int
            advapi32.CloseServiceHandle.restype = ctypes.c_int

            scm = advapi32.OpenSCManagerW(None, None, SC_MANAGER_CONNECT)
            if not scm:
                return None

            try:
                service = advapi32.OpenServiceW(scm, service_name, SERVICE_QUERY_STATUS)
                if not service:
                    return None

                try:
                    status = SERVICE_STATUS_PROCESS()
                    needed = ctypes.c_ulong(0)
                    ok = advapi32.QueryServiceStatusEx(
                        service,
                        0,
                        ctypes.byref(status),
                        ctypes.sizeof(status),
                        ctypes.byref(needed)
                    )
                    if ok:
                        return "RUNNING" if status.dwCurrentState == SERVICE_RUNNING else "STOPPED"
                finally:
                    advapi32.CloseServiceHandle(service)

            finally:
                advapi32.CloseServiceHandle(scm)

        except Exception as e:
            write_debug(f"Service API status check failed ({service_name}): {safe_err_msg(e)}")

        return None

    def get_process_status(self, process_name):
        """Firebird 프로세스 상태를 tasklist 필터로 확인합니다."""
        try:
            code, out, _ = self.run_cmd(f'tasklist /FI "IMAGENAME eq {process_name}" /FO CSV /NH')
            if code == 0 and process_name.lower() in out.lower():
                return "RUNNING"
        except Exception as e:
            write_debug(f"Process status check failed ({process_name}): {safe_err_msg(e)}")

        # 필터 방식이 실패하는 구형 환경 대비 보조 확인
        try:
            code, out, _ = self.run_cmd("tasklist")
            if code == 0 and process_name.lower() in out.lower():
                return "RUNNING"
        except:
            pass

        return "STOPPED"

    def get_status(self):
        status = {}

        for svc in self.services:
            svc_state = self.get_service_status(svc)

            if svc_state is None:
                # API 실패 시에만 기존 sc query 방식으로 보조 확인
                code, out, _ = self.run_cmd(f'sc query "{svc}"')
                out_upper = out.upper()
                is_running = False

                if code == 0:
                    if "RUNNING" in out_upper or " 4  RUNNING" in out_upper or " 4 " in out_upper:
                        is_running = True

                svc_state = "RUNNING" if is_running else "STOPPED"

            status[svc] = svc_state

        for proc in self.processes:
            status[proc] = self.get_process_status(proc)

        return status

    def get_real_db_path(self):
        """
        DB 실제 파일 경로는 무조건 alias.conf의 MPOS_SVR 값에서 가져옵니다.
        기본 경로 추측이나 Alias 접속 문자열 fallback은 사용하지 않습니다.
        """
        alias_name, path = find_mpos_db_info()

        if alias_name and path:
            return path

        return None

    def get_tool_db_target(self):
        """
        gfix / gbak 같은 Firebird 관리 도구에서 사용할 DB 대상.
        반드시 alias.conf에서 읽은 실제 FDB 절대경로를 사용합니다.
        """
        db_path = self.get_real_db_path()

        if not db_path:
            return None

        if not os.path.isabs(db_path):
            return None

        return db_path

    def run(self):
        if self.task_type == 'check_status':
            current_status = self.get_status()

            # Worker가 매번 새로 만들어져도 이전 상태를 클래스 변수로 유지
            if current_status != FirebirdManagerWorker.last_status_snapshot:
                write_debug(f"FB Status Changed: {current_status}", force=True)
                FirebirdManagerWorker.last_status_snapshot = current_status.copy()

            self.status_signal.emit(current_status)
            return

        if self.task_type == 'restart':
            write_debug("Restarting Firebird...", force=True)
            self.log_signal.emit("Firebird 재시작 시작...")
            for svc in self.services:
                self.log_signal.emit(f"서비스 중지: {svc}")
                self.run_cmd(f'net stop "{svc}"')
            for proc in self.processes:
                self.run_cmd(f'taskkill /F /IM "{proc}"')
            time.sleep(3)
            for svc in self.services:
                self.log_signal.emit(f"서비스 시작: {svc}")
                self.run_cmd(f'net start "{svc}"')
            self.log_signal.emit("재시작 완료.")
            self.finished_signal.emit("Firebird 서비스가 재시작되었습니다.", "INFO")
            self.status_signal.emit(self.get_status())

        elif self.task_type == 'repair':
            write_debug("Starting Repair Sequence", force=True)
            self.log_signal.emit(">>> [1,2 에러체크(GFIX)] 시작")
            
            # [FIXED] Force use of Localhost + Alias to ensure correct attachment logic
            # This fixes "Bad parameters" (because gfix treats MPOS_SVR as file) 
            # and helps with "Secondary attachments" by ensuring we connect via Server logic
            db_tool_target = self.get_tool_db_target()

            if not db_tool_target:
                msg = "alias.conf에서 MPOS_SVR 절대경로를 찾지 못했습니다.\nFirebird aliases.conf 설정을 확인하세요."
                self.log_signal.emit(msg)
                write_debug(msg, force=True)
                self.finished_signal.emit(msg, "ERROR")
                return

            if not os.path.exists(db_tool_target):
                msg = f"alias.conf에서 DB 경로를 찾았지만 파일이 존재하지 않습니다.\n\n{db_tool_target}"
                self.log_signal.emit(msg)
                write_debug(msg, force=True)
                self.finished_signal.emit(msg, "ERROR")
                return

            self.log_signal.emit(f"타겟 DB(alias.conf): {db_tool_target}")

            # [FIX Logic] Shutdown 후 대기 시간 추가 (Secondary Attachments 방지)
            self.log_signal.emit("DB 독점 모드 전환 (Shutdown -Force)...")
            cmd_shut = f'"{self.gfix_path}" -shut single -force 0 -user {self.db_user} -password {self.db_password} "{db_tool_target}"'
            rc_shut, out_shut = self.run_cmd_realtime(cmd_shut)

            if rc_shut != 0:
                out_lower = out_shut.lower()

                msg = f"DB 단일 접속 모드 전환 실패로 작업을 중단합니다.\n\n{out_shut[:500]}"

                if "335545106" in out_lower or "unknown isc error" in out_lower:
                    msg = (
                        "Firebird gfix 로그인/접속 오류가 발생했습니다.\n"
                        "DB 파일 경로는 alias.conf에서 정상 확인되었지만, gfix가 DB에 접속하지 못했습니다.\n\n"
                        "확인 필요:\n"
                        "1. Firebird 서비스가 정상 실행 중인지\n"
                        "2. gfix.exe와 Firebird 서비스 버전/비트가 같은지\n"
                        "3. Firebird DB 관리자 계정 접속이 가능한지\n"
                        "4. Firebird 설치 폴더의 firebird.log 상세 오류\n\n"
                        f"오류 내용:\n{out_shut[:500]}"
                    )

                self.log_signal.emit(msg)
                write_debug(f"Repair aborted: shutdown failed\n{out_shut}", force=True)

                try:
                    cmd_online = f'"{self.gfix_path}" -online -user {self.db_user} -password {self.db_password} "{db_tool_target}"'
                    self.run_cmd_realtime(cmd_online)
                except:
                    pass

                self.finished_signal.emit(msg, "ERROR")
                return
            
            # [Crucial Fix] Increased wait time

            self.log_signal.emit("DB 정밀 검사 (Validate)...")
            cmd_val = f'"{self.gfix_path}" -v -full -user {self.db_user} -password {self.db_password} "{db_tool_target}"'
            
            rc, output = self.run_cmd_realtime(cmd_val)
            
            error_found = False
            error_details = ""
            output_lower = output.lower()

            # 접속 자체가 끊긴 경우는 DB 손상 판정이 아니라 점검 실패로 처리
            if "connection lost to database" in output_lower:
                self.log_signal.emit("검증 중 DB 연결이 끊겼습니다. DB를 온라인 상태로 되돌리고 작업을 중단합니다.")
                cmd_online = f'"{self.gfix_path}" -online -user {self.db_user} -password {self.db_password} "{db_tool_target}"'
                self.run_cmd_realtime(cmd_online)
                self.finished_signal.emit("DB 검증 중 연결이 끊겨 작업을 중단했습니다.\nFirebird 재시작 후 다시 시도하세요.", "ERROR")
                write_debug("Repair aborted: connection lost during validation", force=True)
                return

            if "335545106" in output_lower or "unknown isc error" in output_lower:
                self.log_signal.emit("gfix 접속/로그인 오류가 발생했습니다. DB 손상 판정이 아니므로 mend를 진행하지 않습니다.")
                cmd_online = f'"{self.gfix_path}" -online -user {self.db_user} -password {self.db_password} "{db_tool_target}"'
                self.run_cmd_realtime(cmd_online)
                self.finished_signal.emit(
                    "gfix 접속/로그인 오류가 발생했습니다.\n"
                    "DB 손상 복구가 아니라 Firebird 접속 문제입니다.\n\n"
                    "Firebird 설치 폴더의 firebird.log를 확인하세요.",
                    "ERROR"
                )
                write_debug(f"Repair aborted: gfix login/isc error\n{output}", force=True)
                return
                
            if rc != 0 or "error" in output_lower or "corrupt" in output_lower or "damaged" in output_lower:
                error_found = True
                error_details = output

            if not error_found:
                 self.log_signal.emit("검증 결과: 정상 (문제 없음)")
                 # 정상일 때도 온라인 모드로 돌려놔야 함
                 cmd_online = f'"{self.gfix_path}" -online -user {self.db_user} -password {self.db_password} "{db_tool_target}"'
                 self.run_cmd_realtime(cmd_online)
                 self.finished_signal.emit("발견된 에러가 없습니다.", "SUCCESS")
            else:
                 self.log_signal.emit(f"검증 결과: 오류 발견 (Code {rc})")
                 write_debug(f"DB Validation Failed: {error_details}", force=True) # 에러는 파일 기록
                 
                 self.log_signal.emit(">>> [에러 복구(Mend) 시도] (안전 조치)")
                 cmd_mend = f'"{self.gfix_path}" -mend -full -ignore -user {self.db_user} -password {self.db_password} "{db_tool_target}"'
                 self.run_cmd_realtime(cmd_mend)

                 self.log_signal.emit("DB 온라인 전환 (Online)...")
                 cmd_online = f'"{self.gfix_path}" -online -user {self.db_user} -password {self.db_password} "{db_tool_target}"'
                 self.run_cmd_realtime(cmd_online)
                 
                 self.finished_signal.emit(f"DB 에러가 발견되어 복구를 시도했습니다:\n{error_details[:300]}", "ERROR")
            
            write_debug("Repair Sequence Finished")

        elif self.task_type == 'backup_restore':
            write_debug("Starting Backup/Restore Sequence", force=True)
            if not os.path.exists(self.backup_dir): os.makedirs(self.backup_dir)
            bk_file = os.path.join(self.backup_dir, "MPOS_SVR.gbk")
            res_file = os.path.join(self.backup_dir, "MPOS_SVR_restore.FDB")
            if os.path.exists(bk_file):
                try: os.remove(bk_file)
                except: pass
            if os.path.exists(res_file):
                try: os.remove(res_file)
                except: pass

            # Also use alias for Backup to be safe
            db_tool_target = self.get_tool_db_target()

            if not db_tool_target:
                msg = "alias.conf에서 MPOS_SVR 절대경로를 찾지 못했습니다.\nFirebird aliases.conf 설정을 확인하세요."
                self.log_signal.emit(msg)
                write_debug(msg, force=True)
                self.finished_signal.emit(msg, "ERROR")
                return

            if not os.path.exists(db_tool_target):
                msg = f"alias.conf에서 DB 경로를 찾았지만 파일이 존재하지 않습니다.\n\n{db_tool_target}"
                self.log_signal.emit(msg)
                write_debug(msg, force=True)
                self.finished_signal.emit(msg, "ERROR")
                return

            self.log_signal.emit(">>> [5,6 에러복원(림보 백업)] 시작")
            self.log_signal.emit(f"백업 대상 DB(alias.conf 절대경로): {db_tool_target}")

            backup_ok = False
            last_backup_output = ""

            backup_targets = [
                ("alias.conf 절대경로 직접 접속", db_tool_target),
                ("localhost + alias.conf 절대경로 접속", f"127.0.0.1:{db_tool_target}"),
            ]

            for label, source_target in backup_targets:
                try:
                    if os.path.exists(bk_file):
                        os.remove(bk_file)
                except:
                    pass

                self.log_signal.emit(f"백업 시도: {label}")
                cmd_bk = f'"{self.gbak_path}" -b -v -ignore -garbage_collect -limbo -user {self.db_user} -password {self.db_password} "{source_target}" "{bk_file}"'
                rc_bk, out_bk = self.run_cmd_realtime(cmd_bk)
                last_backup_output = out_bk

                if os.path.exists(bk_file):
                    backup_ok = True
                    self.log_signal.emit(f"백업 성공 방식: {label}")
                    break

                # bad parameters면 접속 방식 문제일 가능성이 높으므로 다음 방식으로 재시도
                if "bad parameters on attach or create database" in out_bk.lower():
                    self.log_signal.emit("현재 접속 방식에서 bad parameters 발생. 다른 접속 방식으로 재시도합니다.")
                    continue

                # 다른 종류의 오류면 무리하게 재시도하지 않음
                break

            if not backup_ok:
                 self.log_signal.emit("백업 파일 생성 실패.")
                 write_debug(f"Backup failed: file not created\nLast output:\n{last_backup_output}", force=True)
                 self.finished_signal.emit(f"백업 파일 생성에 실패했습니다.\n\n마지막 오류:\n{last_backup_output[:500]}", "ERROR")
                 return
            
            self.log_signal.emit(f"백업 성공: {bk_file}")
            self.log_signal.emit(">>> [복원(Create)] 시작")
            
            # [FIX] Use 127.0.0.1 prefix for restore target to ensure Server process handles creation
            # and use -rep (replace) to be more robust against zombie files
            restore_target = res_file
            
            # Changed -c (create) to -rep (replace) to handle existing file locks better or overwrite if needed
            cmd_res = f'"{self.gbak_path}" -rep -v -user {self.db_user} -password {self.db_password} "{bk_file}" "{restore_target}"'
            self.run_cmd_realtime(cmd_res)

            if os.path.exists(res_file):
                self.log_signal.emit(f"복원 성공: {res_file}")
                write_debug("Restore success", force=True)
                self.finished_signal.emit("데이터베이스 백업 및 복원(최적화) 작업이 완료되었습니다.", "SUCCESS")
                try:
                    os.startfile(self.backup_dir)
                    _, real_db_path = find_mpos_db_info()
                    target_dir = os.path.dirname(real_db_path) if real_db_path else None
                    if target_dir and os.path.exists(target_dir): os.startfile(target_dir)
                except Exception as ex: pass
            else:
                self.log_signal.emit("복원 파일 생성 실패.")
                write_debug("Restore failed: file not created", force=True)
                self.finished_signal.emit("복원 파일 생성에 실패했습니다.", "ERROR")

# =============================================================================
# [New Feature: Make Empty DB Panel]
# =============================================================================
class MakeEmptyDBPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.is_running = False
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Title
        title = QLabel("매출누락수정")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #c0392b;")
        layout.addWidget(title)

        # Description
        desc = QLabel("선택한 영업일자의 OS_PAY / OS_ORDER 기준 누락 매출을 OS_MASTER에 생성하고, OS_PAY_INFO를 보강합니다.\n작업 전 데이터베이스가 자동으로 백업됩니다.")
        desc.setStyleSheet("font-size: 13px; color: #555;")
        layout.addWidget(desc)

        # Date selector
        date_box = QGroupBox("수정할 매출 날짜 선택")
        date_box.setStyleSheet("font-weight: bold; font-size: 13px;")
        date_layout = QHBoxLayout(date_box)
        self.date_edit = StyledDateEdit()
        date_layout.addWidget(QLabel("영업일자:"))
        date_layout.addWidget(self.date_edit)
        date_layout.addStretch(1)
        layout.addWidget(date_box)

        # Log Area
        self.log = KoreanTextEdit()
        self.log.setReadOnly(True)
        layout.addWidget(self.log)

        # Button
        self.btn_run = QPushButton("수정")
        self.btn_run.setFixedSize(160, 46)
        self.btn_run.setStyleSheet("background-color: #e74c3c; color: white; font-weight: bold; font-size: 15px; border-radius: 5px;")
        self.btn_run.clicked.connect(self.run_process)
        layout.addWidget(self.btn_run, 0, Qt.AlignHCenter)

    def log_msg(self, msg):
        time_str = datetime.datetime.now().strftime("%H:%M:%S")
        self.log.append(f"[{time_str}] {msg}")
        self.log.verticalScrollBar().setValue(self.log.verticalScrollBar().maximum())
        write_debug(f"[SalesMissingFix] {msg}")

    def selected_ymd(self):
        return self.date_edit.date().toString("yyyyMMdd")

    def build_sql(self, sal_ymd):
        insert_master_sql = f"""
insert into OS_MASTER (SAL_YMD, BILL_NO, POS_NO, TBL_NO, SAL_SEQ, IN_TIME, TOT_INWON, SAL_AMT, MENU_DC, DC_AMT, VAT_GB,
                       VAT, SVC, CASH, CARD, GCARD, GC_REP, CRE_AMT, POINT_DC, CLR_CD, JOIN_SAL_NUM, CUST_CD, REM_AMT,
                       CLR_DT, SAL_STATUS, CARD_NO, APV_NO, APV_YMD, ADD_AMT, POINT_GB, VIS_CNT, FGIFT_SCORE, FGIFT_NM,
                       WAIT_NO, CRE_POINT, BCD_NO, FIRST_ORD_NO, ORD_EMPNO, CAL_EMPNO, CAL_TIME, CAL_YN, CAL_GB, SEQ,
                       SAL_DT, CAL_POS_NO, BUFF_SW, UPD_DT, UPD_EMPNO, USE_YN, SEND_YN, SVC_CHARGE, MAINPOS_NO, CODE_DC,
                       SIKGWON, REM_SIKGWON, ORD_EMPNO1, BALANCE_DC, CASHBEE, PROM_DC)
select SAL_YMD, '', POS_NO, TBL_NO, SAL_SEQ, '', 0, ORD_AMT, MDC, 0, '1', VAT, SVC, CASH, CARD, GCARD, 0, CRE_AMT, PDC,
       '', 0, '', 0, '', '', '', '', '', 0, '', 0, 0, '', 0, 0, '', 0, EMP_NO, EMP_NO, substring(UPD_DT from 12 for 8),
       'Y', '', SAL_SEQ, UPD_DT, '001', '0', UPD_DT, EMP_NO, 'Y', 'N', 0, POS_NO, CDC, 0, 0, EMP_NO, 0, 0, RDC
from (select SAL_YMD, SAL_SEQ, min(POS_NO) POS_NO, TBL_NO, EMP_NO, max(ORD_AMT) ORD_AMT, max(PAY_AMT) PAY_AMT,
             max(VAT) VAT, max(CASH) CASH, max(CARD) CARD, max(GCARD) GCARD, max(CRE_AMT) CRE_AMT, max(PDC) PDC,
             max(CDC) CDC, max(MDC) MDC, max(RDC) RDC, max(SVC) SVC, max(UPD_DT) UPD_DT
      from (select SAL_YMD, SAL_SEQ, POS_NO, TBL_NO, max(UPD_EMPNO) EMP_NO, 0 ORD_AMT, sum(PAY_AMT) PAY_AMT,
                   sum(VAT) VAT, sum(PAY_CASH) CASH, sum(PAY_CARD) CARD, sum(PAY_GCARD) GCARD, sum(PAY_CRE) CRE_AMT,
                   0 PDC, 0 CDC, 0 MDC, 0 RDC, 0 SVC, max(UPD_DT) UPD_DT
            from (select SAL_YMD, POS_NO, TBL_NO, SAL_SEQ, PAY_AMT, VAT,
                         case
                           when PAY_KIND = '01' then PAY_AMT
                           else 0
                         end PAY_CASH,
                         case
                           when PAY_KIND = '02' then PAY_AMT
                           else 0
                         end PAY_CARD,
                         case
                           when PAY_KIND = '04' then PAY_AMT
                           else 0
                         end PAY_GCARD,
                         case
                           when PAY_KIND = '03' then PAY_AMT
                           else 0
                         end PAY_CRE,
                         UPD_EMPNO, UPD_DT
                  from OS_PAY
                 where SAL_YMD = '{sal_ymd}' and
                       SAL_SEQ not in (select SAL_SEQ
                                       from OS_MASTER
                                       where SAL_YMD = '{sal_ymd}'))
            group by SAL_YMD, POS_NO, TBL_NO, SAL_SEQ
            union all
            select SAL_YMD, SAL_SEQ, max(POS_NO) POS_NO, max(JOIN_PRE_TBL_NO) TBL_NO, max(UPD_EMPNO) EMP_NO,
                   sum(QTY * UNIT_PRICE) ORD_AMT, sum(AMT) PAY_AMT, sum(VAT) VAT, 0 CASH, 0 CARD, 0 GCARD, 0 CRE_AMT,
                   sum(POINT_DC) PDC, sum(CODE_DC) CDC, sum(MENU_DC) MDC, sum(PROM_DC) RDC, sum(
                   case
                     when ORD_GB = 'S' then (QTY * UNIT_PRICE)
                     else 0
                   end) SVC,
                   max(UPD_DT) UPD_DT
            from OS_ORDER
            where SAL_YMD = '{sal_ymd}' and
                  SAL_SEQ not in (select SAL_SEQ
                                  from OS_MASTER
                                  where SAL_YMD = '{sal_ymd}') and
                  (CLR_CD is null or CLR_CD <> '04')
            group by SAL_YMD, SAL_SEQ)
      group by SAL_YMD, SAL_SEQ, TBL_NO, EMP_NO)
"""
        insert_pay_info_sql = f"""
INSERT INTO OS_PAY_INFO (SAL_YMD, SAL_SEQ, PAY_CMPL_QTY, SEND_YN)
select sal_ymd, sal_Seq, 1, 'N'
from os_master
where sal_Ymd = '{sal_ymd}' and
      sal_Seq not in (select sal_Seq from os_pay_info where sal_ymd = '{sal_ymd}')
"""
        return insert_master_sql, insert_pay_info_sql

    def run_process(self):
        if self.is_running:
            QMessageBox.information(self, "작업 진행 중", "매출누락수정이 이미 진행 중입니다.")
            return
        self.is_running = True
        try:
            self._run_process_impl()
        finally:
            self.is_running = False

    def _run_process_impl(self):
        if get_session_db_host():
            QMessageBox.warning(self, "로컬 전용 기능", "매출누락수정은 현재 PC의 DB 파일을 백업하므로 메인연결에서 실행할 수 없습니다.")
            return
        sal_ymd = self.selected_ymd()
        reply = QMessageBox.warning(
            self,
            "매출누락수정 확인",
            f"선택한 날짜 [{sal_ymd}] 기준으로 매출누락수정 쿼리를 실행합니다.\n작업 전 DB 파일을 백업합니다.\n\n계속 하시겠습니까?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply != QMessageBox.Yes: return

        self.log.clear()
        self.log_msg(f"매출누락수정 시작: {sal_ymd}")
        write_debug(f"Start SalesMissingFix Process: {sal_ymd}", force=True)

        # 1. Backup
        _, db_path = find_mpos_db_info()

        if not db_path:
            self.log_msg("alias.conf에서 MPOS_SVR DB 경로를 찾을 수 없습니다.")
            QMessageBox.critical(self, "오류", "alias.conf에서 MPOS_SVR DB 경로를 찾을 수 없습니다.")
            return

        if not os.path.exists(db_path):
            self.log_msg(f"alias.conf의 DB 파일이 존재하지 않습니다: {db_path}")
            QMessageBox.critical(self, "오류", f"DB 파일 위치를 확인할 수 없습니다.\n\n{db_path}")
            return

        try:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"{os.path.splitext(db_path)[0]}_{timestamp}.FDB"
            shutil.copy2(db_path, backup_name)
            self.log_msg(f"백업 완료: {os.path.basename(backup_name)}")
        except Exception as e:
            self.log_msg(f"백업 실패: {str(e)}")
            QMessageBox.critical(self, "오류", f"백업 실패: {str(e)}")
            return

        # 2. Connection
        con, cur = get_safe_db_connection()
        if not con:
            self.log_msg(get_db_connection_failure_message())
            QMessageBox.critical(self, "오류", get_db_connection_failure_message())
            return

        try:
            self.log_msg("DB 접속 성공.")
            insert_master_sql, insert_pay_info_sql = self.build_sql(sal_ymd)

            self.log_msg("OS_MASTER 누락 매출 생성 중...")
            cur.execute(insert_master_sql)
            master_count = cur.rowcount
            self.log_msg(f"OS_MASTER 처리 완료: {master_count if master_count != -1 else '확인 불가'}건")

            self.log_msg("OS_PAY_INFO 보강 중...")
            cur.execute(insert_pay_info_sql)
            pay_info_count = cur.rowcount
            self.log_msg(f"OS_PAY_INFO 처리 완료: {pay_info_count if pay_info_count != -1 else '확인 불가'}건")

            con.commit()
            self.log_msg("매출누락수정 완료.")
            QMessageBox.information(self, "완료", f"[{sal_ymd}] 매출누락수정이 완료되었습니다.")

            # Open folder
            try:
                os.startfile(os.path.dirname(db_path))
            except:
                pass

        except Exception as e:
            try: con.rollback()
            except: pass
            err_msg = safe_err_msg(e)
            write_debug(f"SalesMissingFix Error: {err_msg}", force=True)
            self.log_msg(f"작업 중 오류: {err_msg}")
            QMessageBox.critical(self, "오류", f"매출누락수정 중 오류 발생:\n{err_msg}")
        finally:
            try: con.close()
            except: pass

# =============================================================================
# [New Feature: DB Delete Panel]
# =============================================================================
class MakeBlankDBPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.progress_dot_count = 0
        self.is_deleting = False
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        title = QLabel("DB삭제")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #c0392b;")
        layout.addWidget(title)

        desc = QLabel(
            "선택한 항목은 삭제에서 제외하고, 나머지 DB 정보를 삭제합니다.\n"
            "DB 정보를 삭제하는 작업이므로 진행 전 데이터베이스가 자동으로 백업됩니다."
        )
        desc.setStyleSheet("font-size: 13px; color: #555;")
        layout.addWidget(desc)

        gb = QGroupBox("삭제에서 제외할 정보 선택")
        gb.setStyleSheet("""
    QGroupBox {
        font-weight: bold;
        font-size: 13px;
        color: #000000;
        border: 1px solid #cccccc;
        margin-top: 10px;
        padding-top: 10px;
    }
    QGroupBox::title {
        subcontrol-origin: margin;
        left: 10px;
        padding: 0 4px;
    }
""")
        gb_layout = QGridLayout(gb)

        self.chk_exclude_sales = QCheckBox("매출 제외")
        self.chk_exclude_store = QCheckBox("매장정보 제외")
        self.chk_exclude_option = QCheckBox("옵션 제외")
        self.chk_exclude_member = QCheckBox("회원정보 제외")
        self.chk_exclude_product = QCheckBox("상품정보 제외")

        chk_style = """
    QCheckBox {
        font-size: 13px;
        font-weight: normal;
        color: #000000;
        padding: 2px;
        min-height: 24px;
    }
    QCheckBox::indicator {
        width: 13px;
        height: 13px;
    }
"""
        checks = [
            self.chk_exclude_sales,
            self.chk_exclude_store,
            self.chk_exclude_option,
            self.chk_exclude_member,
            self.chk_exclude_product,
        ]

        for chk in checks:
            chk.setStyleSheet(chk_style)
            chk.setMinimumHeight(28)
            chk.setFont(QFont("Malgun Gothic", 9))

        gb_layout.addWidget(self.chk_exclude_sales, 0, 0)
        gb_layout.addWidget(self.chk_exclude_store, 0, 1)
        gb_layout.addWidget(self.chk_exclude_option, 1, 0)
        gb_layout.addWidget(self.chk_exclude_member, 1, 1)
        gb_layout.addWidget(self.chk_exclude_product, 2, 0)

        layout.addWidget(gb)

        self.status_label = QLabel("대기 중")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet(
            "background:#ecf0f1; color:#2c3e50; font-weight:bold; "
            "font-size:13px; padding:8px; border-radius:6px;"
        )
        layout.addWidget(self.status_label)

        self.progress_timer = QTimer(self)
        self.progress_timer.timeout.connect(self.pulse_progress)

        self.log = KoreanTextEdit()
        self.log.setReadOnly(True)
        self.log.setStyleSheet("""
            QTextEdit { background: #fdfdfd; border: 2px solid #bdc3c7; border-radius: 8px; padding: 10px; font-size: 12px; color: #2c3e50; selection-background-color: #3498db; }
            QScrollBar:vertical { border: none; background: #f5f5f5; width: 10px; margin: 0px; border-radius: 5px; }
            QScrollBar::handle:vertical { background: #bdc3c7; min-height: 20px; border-radius: 5px; }
        """)
        layout.addWidget(self.log)

        self.btn_delete = QPushButton("삭제")
        self.btn_delete.setFixedSize(170, 46)
        self.btn_delete.setStyleSheet("""
            QPushButton {
                background-color: #c0392b;
                color: white;
                font-weight: bold;
                font-size: 15px;
                border-radius: 5px;
                border: 2px solid #96281b;
            }
            QPushButton:hover {
                background-color: #e74c3c;
                border: 2px solid #ffb3b3;
            }
            QPushButton:pressed {
                background-color: #922b21;
            }
            QPushButton:disabled {
                background-color: #95a5a6;
                border: 2px solid #7f8c8d;
                color: #ecf0f1;
            }
        """)
        self.btn_delete.clicked.connect(self.run_process)
        layout.addWidget(self.btn_delete, 0, Qt.AlignHCenter)

    def pulse_progress(self):
        if not self.is_deleting:
            return

        self.progress_dot_count = (self.progress_dot_count + 1) % 4
        dots = "." * self.progress_dot_count
        self.status_label.setText(f"삭제 진행 중{dots}")
        self.status_label.setStyleSheet(
            "background:#c0392b; color:white; font-weight:bold; "
            "font-size:13px; padding:8px; border-radius:6px;"
        )

    def set_status(self, msg, working=False):
        self.status_label.setText(msg)
        if working:
            self.status_label.setStyleSheet(
                "background:#c0392b; color:white; font-weight:bold; "
                "font-size:13px; padding:8px; border-radius:6px;"
            )
        else:
            self.status_label.setStyleSheet(
                "background:#ecf0f1; color:#2c3e50; font-weight:bold; "
                "font-size:13px; padding:8px; border-radius:6px;"
            )
        QApplication.processEvents()

    def log_msg(self, msg):
        time_str = datetime.datetime.now().strftime("%H:%M:%S")
        self.log.append(f"[{time_str}] {msg}")
        self.log.verticalScrollBar().setValue(self.log.verticalScrollBar().maximum())
        write_debug(f"[DBDelete] {msg}", force=True)
        QApplication.processEvents()

    def find_option_script_path(self):
        base_dir = get_base_path()
        target = os.path.join(base_dir, "SS_OPTION.txt")
        if os.path.exists(target):
            return target

        if hasattr(sys, '_MEIPASS'):
            target = os.path.join(sys._MEIPASS, "SS_OPTION.txt")
            if os.path.exists(target):
                return target

        return None

    def restore_default_options(self, cur):
        """
        옵션을 완전 삭제하면 기본 프로그램 옵션도 사라져 문제가 될 수 있으므로
        SS_OPTION.txt 기준으로 기본 옵션을 다시 복원합니다.
        '옵션 제외'를 체크하지 않은 경우에만 실행됩니다.
        """
        script_path = self.find_option_script_path()

        if not script_path:
            raise Exception("기본 옵션설정을 찾을 수 없어 복원을 진행할 수 없습니다.")

        lines = read_file_safe(script_path)

        if not lines:
            raise Exception("기본 옵션설정 내용이 비어 있어 복원을 진행할 수 없습니다.")

        self.log_msg("옵션 기본값 복원 중...")

        full_sql = "".join(lines)
        commands = full_sql.split(';')

        def convert_sql(sql_txt):
            try:
                return sql_txt.encode('cp949').decode('cp1252')
            except:
                return sql_txt

        restored_count = 0

        for cmd in commands:
            cmd = cmd.strip()
            if not cmd:
                continue

            cur.execute(convert_sql(cmd))
            restored_count += 1

            if restored_count % 20 == 0:
                self.log_msg(f"옵션 복원 진행 중... {restored_count}개 명령 실행")

        self.log_msg(f"옵션 기본값 복원 완료: {restored_count}개 명령 실행")

    def get_delete_groups(self):
        groups = []

        if not self.chk_exclude_sales.isChecked():
            groups.append((
                "매출정보 삭제",
                [
                    "delete from os_pay",
                    "delete from os_pay_info",
                    "delete from os_order",
                    "delete from os_order_h",
                    "delete from os_master",
                    "delete from oc_register",
                    "delete from oc_register_money",
                    "delete from ac_info",
                    "delete from os_trans",
                    "delete from os_trans_list",
                ]
            ))

        if not self.chk_exclude_store.isChecked():
            groups.append((
                "매장정보 / 간편결제 / 배달정보 삭제",
                [
                    "delete from cm_terminal",
                    "delete from cm_terminal_pos",
                    "delete from di_calllist",
                    "delete from cm_store",
                    "delete from ss_master",
                ]
            ))

        if not self.chk_exclude_option.isChecked():
            groups.append((
                "옵션정보 삭제",
                [
                    "delete from ss_option",
                    "delete from ss_option_pos",
                ]
            ))

        if not self.chk_exclude_member.isChecked():
            groups.append((
                "회원정보 삭제",
                [
                    "delete from ms_master",
                    "delete from ms_point",
                    "delete from ms_point_detail",
                    "delete from ms_point_cancel",
                    "delete from ms_master_history",
                    "delete from ms_card",
                ]
            ))

        if not self.chk_exclude_product.isChecked():
            groups.append((
                "상품정보 삭제",
                [
                    "delete from PI_1",
                    "delete from PI_2",
                    "delete from PI_3",
                    "delete from PI_KIOSK_C_SET",
                    "delete from PI_KIOSK_SET",
                    "delete from PI_MASTER_POPUP_SUB",
                    "delete from PI_MASTER_SUB",
                    "delete from PI_master",
                    "delete from PI_master_history",
                    "delete from PI_option",
                    "delete from PI_relcode",
                    "delete from PI_setgroup",
                    "delete from PI_setitem",
                ]
            ))

        return groups

    def run_process(self):
        if get_session_db_host():
            QMessageBox.warning(self, "로컬 전용 기능", "DB삭제는 현재 PC의 DB 파일을 백업하므로 메인연결에서 실행할 수 없습니다.")
            return
        reply = QMessageBox.warning(
            self,
            "DB삭제 경고",
            "DB 정보를 삭제하는 작업입니다.\n"
            "선택한 제외 항목은 유지하고, 나머지 정보는 삭제됩니다.\n\n"
            "백업은 자동으로 진행됩니다.\n\n"
            "정말 진행하시겠습니까?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply != QMessageBox.Yes:
            return

        groups = self.get_delete_groups()

        if not groups:
            QMessageBox.information(self, "알림", "모든 항목이 제외되어 삭제할 정보가 없습니다.")
            return

        self.log.clear()
        self.is_deleting = True
        self.progress_dot_count = 0
        self.progress_timer.start(350)
        self.btn_delete.setEnabled(False)
        QApplication.setOverrideCursor(Qt.WaitCursor)
        self.set_status("삭제 준비 중...", True)

        try:
            self.log_msg("DB삭제 작업을 시작합니다.")

            _, db_path = find_mpos_db_info()

            if not db_path:
                self.log_msg("alias.conf에서 MPOS_SVR DB 경로를 찾을 수 없습니다.")
                QMessageBox.critical(self, "오류", "alias.conf에서 MPOS_SVR DB 경로를 찾을 수 없습니다.")
                return

            if not os.path.exists(db_path):
                self.log_msg(f"alias.conf의 DB 파일이 존재하지 않습니다: {db_path}")
                QMessageBox.critical(self, "오류", f"DB 파일 위치를 확인할 수 없습니다.\n\n{db_path}")
                return

            try:
                self.set_status("DB 백업 중...", True)
                timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                backup_name = f"{os.path.splitext(db_path)[0]}_{timestamp}.FDB"
                shutil.copy2(db_path, backup_name)
                self.log_msg(f"백업 완료: {os.path.basename(backup_name)}")
            except Exception as e:
                self.log_msg(f"백업 실패: {safe_err_msg(e)}")
                QMessageBox.critical(self, "오류", f"백업 실패:\n{safe_err_msg(e)}")
                return

            con, cur = get_safe_db_connection()

            if not con:
                self.log_msg("DB 접속 실패.")
                QMessageBox.critical(self, "오류", get_db_connection_failure_message())
                return

            try:
                self.log_msg("DB 접속 성공.")

                total_sql_count = 0
                option_restore_needed = not self.chk_exclude_option.isChecked()

                for group_name, sql_list in groups:
                    self.log_msg(f">> {group_name}")

                    for sql in sql_list:
                        try:
                            self.set_status(f"삭제 진행 중: {sql}", True)
                            self.log_msg(f"실행 중: {sql}")
                            cur.execute(sql)
                            total_sql_count += 1
                            self.log_msg(f"실행 완료: {sql}")
                        except Exception as e:
                            raise Exception(f"{group_name} 중 오류\nSQL: {sql}\n오류: {safe_err_msg(e)}")

                if option_restore_needed:
                    self.set_status("옵션 기본값 복원 중...", True)
                    self.restore_default_options(cur)

                    self.set_status("옵션 필수값 보정 중...", True)
                    ensure_ss_option_pos_002_y(cur, self.log_msg, force=True)

                # 요청사항: 모든 삭제 후 서버전송 데이터는 무조건 한 번 더 삭제
                self.log_msg("최종 서버전송 데이터 재삭제 실행")
                for sql in ["delete from os_trans", "delete from os_trans_list"]:
                    self.set_status(f"최종 삭제 진행 중: {sql}", True)
                    self.log_msg(f"최종 실행 중: {sql}")
                    cur.execute(sql)
                    total_sql_count += 1
                    self.log_msg(f"최종 실행 완료: {sql}")

                con.commit()

                self.set_status("DB삭제 완료", False)
                self.log_msg(f"작업 완료. 실행된 삭제 명령: {total_sql_count}개")
                QMessageBox.information(self, "완료", "DB삭제 작업이 완료되었습니다.")

                try:
                    os.startfile(os.path.dirname(db_path))
                except:
                    pass

            except Exception as e:
                try:
                    con.rollback()
                except:
                    pass

                err_msg = safe_err_msg(e)
                self.set_status("DB삭제 실패", False)
                self.log_msg(f"작업 중 오류 발생: {err_msg}")
                write_debug(f"DBDelete Error: {err_msg}", force=True)
                QMessageBox.critical(self, "오류", f"DB삭제 중 오류가 발생했습니다.\n\n{err_msg}")

            finally:
                try:
                    con.close()
                except:
                    pass

        finally:
            self.is_deleting = False
            self.progress_timer.stop()
            self.btn_delete.setEnabled(True)
            QApplication.restoreOverrideCursor()
            if self.status_label.text().startswith("삭제 진행 중"):
                self.set_status("대기 중", False)

# =============================================================================
# [Panels]
# =============================================================================
class AuthPanel(QWidget):
    req_stop_timer = pyqtSignal()
    req_start_timer = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.current_data = {}
        self.ss_data_list = []  
        self.pos_buttons = []   
        self.selected_pos_index = -1
        self.init_ui()
        QTimer.singleShot(500, self.load_current_data)

    def init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10) 
        layout.setSpacing(15)

        left = QGroupBox("현재 정보")
        left.setStyleSheet("QGroupBox{font-weight:bold; font-size:13px; border:2px solid #3498db; border-radius:10px; margin-top:10px;} QGroupBox::title{subcontrol-origin:margin; left:10px;}")
        self.grid = QGridLayout() 
        self.grid.setSpacing(10)
        self.grid.setContentsMargins(10, 15, 10, 10)
        self.labels = {}
        
        # [DB 정보]
        lbl_db_sec = QLabel("[ DB 정보 ]")
        lbl_db_sec.setStyleSheet("font-weight:bold; color:#2980b9; margin-bottom:5px;")
        self.grid.addWidget(lbl_db_sec, 0, 0, 1, 2)
        
        self.grid.addWidget(QLabel("인덱스 (CM) :"), 1, 0)
        self.labels['store_cd'] = self.create_value_label("-")
        self.grid.addWidget(self.labels['store_cd'], 1, 1)
        self.grid.addWidget(QLabel("매장명 (CM) :"), 2, 0)
        self.labels['store_nm'] = self.create_value_label("-")
        self.grid.addWidget(self.labels['store_nm'], 2, 1)
        self.grid.addWidget(QLabel("POS 번호 :"), 3, 0)
        self.pos_btn_container = QWidget()
        self.pos_btn_layout = QGridLayout(self.pos_btn_container)
        self.pos_btn_layout.setContentsMargins(0, 0, 0, 0)
        self.pos_btn_layout.setSpacing(5)
        self.pos_btn_layout.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.grid.addWidget(self.pos_btn_container, 3, 1)
        self.grid.addWidget(QLabel("매장명 (SS) :"), 4, 0)
        self.labels['aff_nm'] = self.create_value_label("-")
        self.grid.addWidget(self.labels['aff_nm'], 4, 1)
        self.grid.addWidget(QLabel("컴퓨터명 (SS) :"), 5, 0)
        self.labels['pos_nm'] = self.create_value_label("-")
        self.grid.addWidget(self.labels['pos_nm'], 5, 1)
        self.grid.addWidget(QLabel("인덱스 (SS) :"), 6, 0)
        self.labels['ss_store_cd'] = self.create_value_label("-")
        self.grid.addWidget(self.labels['ss_store_cd'], 6, 1)
        
        # 구분선
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setFrameShadow(QFrame.Sunken)
        self.grid.addWidget(line, 7, 0, 1, 2)

        # [시스템 정보]
        lbl_sys_sec = QLabel("[ 시스템 정보 ]")
        lbl_sys_sec.setStyleSheet("font-weight:bold; color:#8e44ad; margin-top:5px; margin-bottom:5px;")
        self.grid.addWidget(lbl_sys_sec, 8, 0, 1, 2)
        
        self.grid.addWidget(QLabel("인증된 인덱스 :"), 9, 0)
        self.labels['reg_sc'] = self.create_value_label("확인 중...")
        self.labels['reg_sc'].setStyleSheet("background: #fdf2e9; padding: 6px; border-radius: 6px; border: 1px solid #e67e22; font-size: 12px; font-weight: bold;")
        self.grid.addWidget(self.labels['reg_sc'], 9, 1)
        
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Expanding)
        self.grid.addWidget(spacer, 10, 0)

        left.setLayout(self.grid)

        right = QGroupBox("변경 입력 및 결과")
        right.setStyleSheet("QGroupBox{font-weight:bold; font-size:13px; border:2px solid #e67e22; border-radius:10px; margin-top:10px;} QGroupBox::title{subcontrol-origin:margin; left:10px;}")
        rl = QVBoxLayout()
        rl.setSpacing(15)
        rl.setContentsMargins(10, 15, 10, 10)
        
        # [DB 정보 수정 헤더]
        lbl_edit_sec = QLabel("[ DB 정보 수정 ]")
        lbl_edit_sec.setStyleSheet("font-weight:bold; color:#2980b9; margin-bottom:5px;")
        rl.addWidget(lbl_edit_sec)

        form = QFormLayout()
        form.setSpacing(10)
        self.e_cd = KoreanLineEdit()
        self.e_nm = KoreanLineEdit()
        self.e_pos = KoreanLineEdit()
        for e in (self.e_cd, self.e_nm, self.e_pos):
            e.setStyleSheet("padding:6px; border:1px solid #ccc; border-radius:6px; font-size:12px;")
        form.addRow("변경 인덱스 :", self.e_cd)
        form.addRow("변경 매장명 :", self.e_nm)
        form.addRow("변경 컴퓨터명 :", self.e_pos)
        btn = QPushButton("변경 적용")
        btn.setFixedHeight(45)
        btn.setStyleSheet("background:#e74c3c; color:white; font-weight:bold; font-size:14px; border-radius:22px;")
        btn.clicked.connect(self.apply_changes)
        form.addRow("", btn)
        rl.addLayout(form)
        self.log = KoreanTextEdit()
        self.log.setReadOnly(True)
        self.log.setStyleSheet("""
            QTextEdit { background: #fdfdfd; border: 2px solid #bdc3c7; border-radius: 8px; padding: 8px; font-size: 11px; color: #2c3e50; selection-background-color: #3498db; }
            QScrollBar:vertical { border: none; background: #f5f5f5; width: 10px; margin: 0px; border-radius: 5px; }
            QScrollBar::handle:vertical { background: #bdc3c7; min-height: 20px; border-radius: 5px; }
        """)
        rl.addWidget(self.log, 1)
        right.setLayout(rl)
        layout.addWidget(left, 1)
        layout.addWidget(right, 1)

    def create_value_label(self, text):
        lbl = KoreanLineEdit(text)
        lbl.setReadOnly(True)
        lbl.setAlignment(Qt.AlignCenter)
        lbl.setStyleSheet("background: white; padding: 6px; border-radius: 6px; border: 1px solid #ddd; font-size: 12px;")
        return lbl

    def log_msg(self, msg, err=False):
        try: txt_to_show = str(msg)
        except: txt_to_show = safe_err_msg(msg)
        color = "#c0392b" if err else "#27ae60"
        self.log.append(f'<span style="color:{color};">{txt_to_show}</span>')
        self.log.verticalScrollBar().setValue(self.log.verticalScrollBar().maximum())
        write_debug(f"[AuthPanel] {txt_to_show}")

    def safe_decode(self, v):
        if v is None: return ""
        try:
            if isinstance(v, str): return v.encode('cp1252').decode('cp949', errors='replace').strip()
            if isinstance(v, bytes): return v.decode('cp949', errors='replace').strip()
            return str(v).strip()
        except: return str(v).strip()

    def to_db_str(self, text):
        if not text: return None
        try: return text.encode('cp949').decode('cp1252')
        except: return text

    def load_current_data(self):
        reg_val = get_registry_sc_value()
        self.labels['reg_sc'].setText(reg_val)

        # 접속 실패 시 이전 매장/POS 정보가 화면에 남지 않도록 먼저 초기화합니다.
        self.current_data = {}
        self.ss_data_list = []
        self.selected_pos_index = -1
        for key in ('store_cd', 'store_nm', 'aff_nm', 'pos_nm', 'ss_store_cd'):
            self.labels[key].setText("-")
        self.update_pos_buttons()

        con, cur = get_safe_db_connection()
        if not con:
            self.log_msg(get_db_connection_failure_message(), True)
            return

        try:
            cur.execute("SELECT FIRST 1 STORE_CD, STORE_NM FROM CM_STORE")
            row = cur.fetchone()
            if row:
                self.labels['store_cd'].setText(self.safe_decode(row[0]))
                self.labels['store_nm'].setText(self.safe_decode(row[1]))
                self.current_data['store_cd'] = self.safe_decode(row[0])
                self.current_data['store_nm'] = self.safe_decode(row[1])
            cur.execute("SELECT POS_NO, AFF_NM, POS_NM, STORE_CD FROM SS_MASTER ORDER BY POS_NO")
            rows = cur.fetchall()
            self.ss_data_list = []
            if rows:
                for r in rows:
                    data = {
                        'pos_no': self.safe_decode(r[0]),
                        'aff_nm': self.safe_decode(r[1]),
                        'pos_nm': self.safe_decode(r[2]),
                        'store_cd': self.safe_decode(r[3])
                    }
                    self.ss_data_list.append(data)
                self.update_pos_buttons()
                if self.ss_data_list: self.select_pos(0)
            else: self.log_msg("SS_MASTER 데이터가 없습니다.", True)
        except Exception as e: 
            self.log_msg(f"Load: {safe_err_msg(e)}", True)
        finally:
            try: con.close()
            except: pass

    def update_pos_buttons(self):
        while self.pos_btn_layout.count():
            child = self.pos_btn_layout.takeAt(0)
            if child.widget(): child.widget().deleteLater()
        self.pos_buttons = []
        cols_per_row = 3
        for i, data in enumerate(self.ss_data_list):
            pos_no = data['pos_no']
            btn = QPushButton(pos_no)
            btn.setFixedSize(50, 30)
            btn.setCheckable(True)
            btn.clicked.connect(partial(self.select_pos, i))
            row = i // cols_per_row
            col = i % cols_per_row
            self.pos_btn_layout.addWidget(btn, row, col)
            self.pos_buttons.append(btn)

    def select_pos(self, index):
        if not self.ss_data_list or index < 0 or index >= len(self.ss_data_list): return
        self.selected_pos_index = index
        data = self.ss_data_list[index]
        self.labels['aff_nm'].setText(data['aff_nm'])
        self.labels['pos_nm'].setText(data['pos_nm'])
        self.labels['ss_store_cd'].setText(data['store_cd'])
        self.current_data['aff_nm'] = data['aff_nm']
        self.current_data['pos_nm'] = data['pos_nm']
        self.current_data['ss_store_cd'] = data['store_cd']
        for i, btn in enumerate(self.pos_buttons):
            if i == index:
                btn.setChecked(True)
                btn.setStyleSheet("QPushButton { background-color: #2980b9; color: white; font-weight: bold; border: 2px solid #2c3e50; border-radius: 5px; }")
            else:
                btn.setChecked(False)
                btn.setStyleSheet("QPushButton { background-color: #ecf0f1; color: #2c3e50; border: 1px solid #bdc3c7; border-radius: 5px; } QPushButton:hover { background-color: #dfe6e9; }")

    def apply_changes(self):
        cd = self.e_cd.text().strip()
        nm = self.e_nm.text().strip()
        pos = self.e_pos.text().strip()
        if self.selected_pos_index < 0 or self.selected_pos_index >= len(self.ss_data_list):
            self.log_msg("선택된 POS 정보가 없습니다.", True)
            return
        target_pos_data = self.ss_data_list[self.selected_pos_index]
        target_pos_no = target_pos_data['pos_no']
        is_main_pos = (self.selected_pos_index == 0)
        curr_cd = self.current_data.get('store_cd', '')
        curr_nm = self.current_data.get('store_nm', '')
        if not cd and not nm and not pos:
            self.log_msg("변경할 내용을 입력하세요.", True)
            return
        
        con, cur = get_safe_db_connection()
        if not con:
            self.log_msg(get_db_connection_failure_message(), True)
            return

        try:
            changes_log = []
            b_cd = self.to_db_str(cd) if cd else None
            b_nm = self.to_db_str(nm) if nm else None
            b_pos = self.to_db_str(pos) if pos else None
            if cd:
                if is_main_pos:
                    cur.execute("UPDATE CM_STORE SET STORE_CD = ?", (b_cd,))
                    changes_log.append(f"[CM] 인덱스: {curr_cd} -> {cd}")
                b_pos_no = self.to_db_str(target_pos_no)
                cur.execute("UPDATE SS_MASTER SET STORE_CD = ? WHERE POS_NO = ?", (b_cd, b_pos_no))
                changes_log.append(f"[POS {target_pos_no}] 인덱스 변경: {cd}")
            if nm:
                if is_main_pos:
                    cur.execute("UPDATE CM_STORE SET STORE_NM = ?", (b_nm,))
                    changes_log.append(f"[CM] 매장명: {curr_nm} -> {nm}")
                b_pos_no = self.to_db_str(target_pos_no)
                cur.execute("UPDATE SS_MASTER SET AFF_NM = ? WHERE POS_NO = ?", (b_nm, b_pos_no))
                changes_log.append(f"[POS {target_pos_no}] 매장명(AFF_NM) 변경: {nm}")
            if pos:
                b_pos_no = self.to_db_str(target_pos_no)
                cur.execute("UPDATE SS_MASTER SET POS_NM = ? WHERE POS_NO = ?", (b_pos, b_pos_no))
                changes_log.append(f"[POS {target_pos_no}] PC명 변경: {pos}")
            con.commit()
            self.log_msg(f"성공적으로 변경되었습니다! (POS: {target_pos_no})")
            for log in changes_log: self.log_msg(f" - {log}")
            
            try: con.close()
            except: pass
            
            self.load_current_data()
            if self.selected_pos_index >= 0: self.select_pos(self.selected_pos_index)
            self.e_cd.clear(); self.e_nm.clear(); self.e_pos.clear()
        except Exception as e:
            try: con.rollback()
            except: pass
            try: con.close()
            except: pass
            self.log_msg(f"실패: {safe_err_msg(e)}", True)

class OpenDatePanel(QWidget):
    def __init__(self):
        super().__init__()
        self.db_key_map = {}
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(5)
        top_layout = QHBoxLayout()
        lbl_title = QLabel("최근 날짜 순 30개만 불러옵니다.")
        lbl_title.setStyleSheet("font-weight: bold; color: #2980b9;")
        btn_refresh = QPushButton("새로고침")
        btn_refresh.setFixedWidth(100)
        btn_refresh.setStyleSheet("background-color: #3498db; color: white; border-radius: 4px; padding: 5px;")
        btn_refresh.clicked.connect(self.load_data)
        btn_save = QPushButton("적용")
        btn_save.setFixedWidth(100)
        btn_save.setStyleSheet("background-color: #e74c3c; color: white; border-radius: 4px; padding: 5px;")
        btn_save.clicked.connect(self.save_data)
        top_layout.addWidget(lbl_title)
        top_layout.addStretch(1)
        top_layout.addWidget(btn_refresh)
        top_layout.addWidget(btn_save)
        layout.addLayout(top_layout)
        self.table = QTableWidget()
        self.table.setItemDelegate(KoreanDelegate(self.table))
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["영업일자\n(SAL_YMD)", "개점일시\n(OPEN_DT)", "마감일시\n(CLOSE_DT)", "등록일시\n(REG_DT)", "수정일시\n(UPD_DT)"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        self.table.setColumnWidth(0, 90) 
        font = QFont()
        font.setPointSize(9)
        self.table.setFont(font)
        self.table.setStyleSheet("""
            QTableWidget { border: 1px solid #bdc3c7; border-radius: 5px; background: #fff; }
            QScrollBar:vertical { border: none; background: #f5f5f5; width: 10px; margin: 0px; border-radius: 5px; }
            QScrollBar::handle:vertical { background: #bdc3c7; min-height: 20px; border-radius: 5px; }
            QScrollBar::handle:vertical:hover { background: #95a5a6; }
        """)
        layout.addWidget(self.table)
        self.result_log = KoreanTextEdit()
        self.result_log.setReadOnly(True)
        self.result_log.setMaximumHeight(100)
        self.result_log.setStyleSheet("""
            QTextEdit { background: #fdfdfd; border: 1px solid #bdc3c7; border-radius: 5px; padding: 5px; font-size: 11px; color: #2c3e50; selection-background-color: #3498db; }
            QScrollBar:vertical { border: none; background: #f5f5f5; width: 10px; margin: 0px; border-radius: 5px; }
            QScrollBar::handle:vertical { background: #bdc3c7; min-height: 20px; border-radius: 5px; }
        """)
        layout.addWidget(self.result_log)

    def to_db_str(self, text):
        if not text: return None
        try: return text.encode('cp949').decode('cp1252')
        except: return text

    def load_data(self):
        # 접속 실패 시 이전 DB의 날짜 데이터가 남지 않도록 먼저 비웁니다.
        self.table.setRowCount(0)
        self.db_key_map = {}
        con, cur = get_safe_db_connection()
        if not con:
            self.result_log.append(get_db_connection_failure_message())
            return
        try:
            query = "SELECT FIRST 30 SAL_YMD, OPEN_DT, CLOSE_DT, REG_DT, UPD_DT FROM OC_REGISTER ORDER BY SAL_YMD DESC"
            cur.execute(query)
            rows = cur.fetchall()
            rows.reverse()
            self.table.setRowCount(len(rows))
            for i, row in enumerate(rows):
                sal_ymd = self.safe_decode(row[0])
                self.db_key_map[i] = sal_ymd
                
                item_ymd = QTableWidgetItem(sal_ymd)
                item_ymd.setData(Qt.UserRole, sal_ymd)
                self.table.setItem(i, 0, item_ymd)

                for j in range(1, 5):
                    val = self.safe_decode(row[j])
                    item = QTableWidgetItem(val)
                    item.setData(Qt.UserRole, val)
                    self.table.setItem(i, j, item)
            self.table.scrollToBottom()
            self.result_log.append(f"최근 데이터 {len(rows)}건 로드 완료.")
        except Exception as e:
            self.result_log.append(f"로드 실패: {safe_err_msg(e)}")
        finally:
            try: con.close()
            except: pass

    def safe_decode(self, v):
        if v is None: return ""
        try:
            if isinstance(v, str): return v.encode('cp1252').decode('cp949', errors='replace').strip()
            if isinstance(v, bytes): return v.decode('cp949', errors='replace').strip()
            return str(v).strip()
        except: return str(v).strip()

    def save_data(self):
        con, cur = get_safe_db_connection()
        if not con:
            self.result_log.append(get_db_connection_failure_message())
            return
        try:
            updated_count = 0
            col_names = ["SAL_YMD", "OPEN_DT", "CLOSE_DT", "REG_DT", "UPD_DT"]
            for i in range(self.table.rowCount()):
                target_ymd = self.db_key_map.get(i)
                if not target_ymd: continue
                
                vals = []
                changes = []
                has_change = False
                
                for j in range(5):
                    item = self.table.item(i, j)
                    new_txt = item.text().strip() if item else ""
                    old_txt = item.data(Qt.UserRole)
                    if new_txt != old_txt:
                        has_change = True
                        changes.append(f"{col_names[j]}: {old_txt} -> {new_txt}")
                    vals.append(self.to_db_str(new_txt))

                if has_change:
                    sql = "UPDATE OC_REGISTER SET SAL_YMD=?, OPEN_DT=?, CLOSE_DT=?, REG_DT=?, UPD_DT=? WHERE SAL_YMD=?"
                    cur.execute(sql, vals + [self.to_db_str(target_ymd)])
                    updated_count += 1
                    self.result_log.append(f"Row {i+1} 수정: {', '.join(changes)}")
            if updated_count > 0:
                con.commit()
                self.result_log.append(f"총 {updated_count}건 적용 완료.")
                QMessageBox.information(self, "성공", "데이터가 수정되었습니다.")
                try: con.close()
                except: pass
                self.load_data() 
            else:
                try: con.close()
                except: pass
                self.result_log.append("변경된 내용이 없습니다.")
        except Exception as e:
            try: con.rollback()
            except: pass
            try: con.close()
            except: pass
            self.result_log.append(f"적용 실패: {safe_err_msg(e)}")
            QMessageBox.critical(self, "오류", f"업데이트 중 오류 발생:\n{safe_err_msg(e)}")

class DiskCleanupPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.worker = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        top_layout = QHBoxLayout()
        lbl_title = QLabel("시스템 임시 파일과 모든 사용자 캐시를 정리합니다.")
        lbl_title.setStyleSheet(
            "font-weight: bold; color: #2980b9; font-size: 14px;"
        )

        self.btn_start = QPushButton("정리 시작")
        self.btn_start.setFixedWidth(110)
        self.btn_start.setFixedHeight(35)
        self.btn_start.setStyleSheet(
            "QPushButton { background-color: #27ae60; color: white; "
            "font-weight: bold; border-radius: 5px; font-size: 13px; } "
            "QPushButton:hover { background-color: #2ecc71; } "
            "QPushButton:disabled { background-color: #95a5a6; }"
        )
        self.btn_start.clicked.connect(self.start_cleanup)

        self.btn_stop = QPushButton("정리 중지")
        self.btn_stop.setFixedWidth(110)
        self.btn_stop.setFixedHeight(35)
        self.btn_stop.setEnabled(False)
        self.btn_stop.setStyleSheet(
            "QPushButton { background-color: #e74c3c; color: white; "
            "font-weight: bold; border-radius: 5px; font-size: 13px; } "
            "QPushButton:hover { background-color: #c0392b; } "
            "QPushButton:disabled { background-color: #bdc3c7; }"
        )
        self.btn_stop.clicked.connect(self.stop_cleanup)

        top_layout.addWidget(lbl_title)
        top_layout.addStretch(1)
        top_layout.addWidget(self.btn_start)
        top_layout.addWidget(self.btn_stop)
        layout.addLayout(top_layout)

        lbl_note = QLabel(
            "숨김 프로필을 포함해 C:\\Users의 AppData\\Local·LocalLow를 확인합니다. "
            "Adobe와 Melon 폴더는 권한을 다시 확보해 삭제하고, 사용 중인 파일은 재부팅 삭제로 예약합니다."
        )
        lbl_note.setWordWrap(True)
        lbl_note.setStyleSheet(
            "QLabel { color: #7f6000; background: #fff8dc; "
            "border: 1px solid #e6c65c; border-radius: 5px; "
            "padding: 6px 8px; font-size: 11px; }"
        )
        layout.addWidget(lbl_note)

        self.log = KoreanTextEdit()
        self.log.setReadOnly(True)
        self.log.setStyleSheet("""
            QTextEdit { background: #fdfdfd; border: 2px solid #bdc3c7;
                border-radius: 8px; padding: 10px; font-size: 12px;
                color: #2c3e50; selection-background-color: #3498db; }
            QScrollBar:vertical { border: none; background: #f5f5f5;
                width: 10px; margin: 0px; border-radius: 5px; }
            QScrollBar::handle:vertical { background: #bdc3c7;
                min-height: 20px; border-radius: 5px; }
        """)
        layout.addWidget(self.log)

    def start_cleanup(self):
        if self.worker and self.worker.isRunning():
            QMessageBox.information(self, "알림", "디스크 정리가 이미 진행 중입니다.")
            return

        reply = QMessageBox.question(
            self,
            "디스크 정리",
            "모든 사용자 프로필의 임시 파일을 정리하고,\n"
            "AppData\\Local 및 LocalLow의 Adobe/Melon 폴더를 삭제합니다.\n\n"
            "실행 중인 Adobe 또는 Melon 프로그램은 먼저 종료하는 것이 좋습니다.\n\n"
            "계속 진행하시겠습니까?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return

        self.log.clear()
        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.btn_stop.setText("정리 중지")

        self.worker = DiskCleanupWorker()
        self.worker.log_signal.connect(self.log_msg)
        self.worker.finished_signal.connect(self.on_finished)
        self.worker.start()

    def stop_cleanup(self):
        if not self.worker or not self.worker.isRunning():
            return
        self.btn_stop.setEnabled(False)
        self.btn_stop.setText("중지 요청됨")
        self.log_msg("중지 요청을 전달했습니다. 현재 파일 처리가 끝나면 안전하게 멈춥니다.")
        self.worker.request_stop()

    def log_msg(self, msg):
        self.log.append(msg)
        self.log.verticalScrollBar().setValue(
            self.log.verticalScrollBar().maximum()
        )
        write_debug(f"[DiskCleanup] {msg}")

    def on_finished(self, msg, status):
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.btn_stop.setText("정리 중지")

        if status == "SUCCESS":
            QMessageBox.information(self, "완료", msg)
        elif status == "CANCELLED":
            QMessageBox.information(self, "중지됨", msg)
        elif status == "WARNING":
            QMessageBox.warning(self, "완료 및 확인 필요", msg)
        else:
            QMessageBox.critical(self, "오류", msg)
class FirebirdPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.monitor_worker = None
        self.task_worker = None
        
        self.timer_check = QTimer(self)
        self.timer_check.timeout.connect(self.check_status)
        paths = self.find_fb_paths()
        self.gfix_path = paths.get('gfix')
        self.gbak_path = paths.get('gbak')
        self.init_ui()
        
    def showEvent(self, event):
        self.check_status()
        self.timer_check.start(2000)
        
    def hideEvent(self, event):
        self.timer_check.stop()

    def find_fb_paths(self):
        bases = [r"C:\Program Files\Firebird\Firebird_2_5\bin", r"C:\Program Files (x86)\Firebird\Firebird_2_5\bin"]
        res = {'gfix': None, 'gbak': None}
        for base in bases:
            gfix = os.path.join(base, "gfix.exe"); gbak = os.path.join(base, "gbak.exe")
            if os.path.exists(gfix) and not res['gfix']: res['gfix'] = gfix
            if os.path.exists(gbak) and not res['gbak']: res['gbak'] = gbak
        write_debug(f"Firebird Tools Found: {res}", force=True)
        return res
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)
        title_frame = QHBoxLayout()
        lbl_title = QLabel("Firebird DB 에러 복구 도구")
        lbl_title.setStyleSheet("font-weight: bold; font-size: 15px; color: #2c3e50;")
        install_status = "설치됨" if self.gfix_path and self.gbak_path else "미설치 (경로 확인 필요)"
        lbl_status = QLabel(install_status)
        lbl_status.setStyleSheet(f"color: {'green' if self.gfix_path else 'red'}; font-weight: bold;")
        title_frame.addWidget(lbl_title)
        title_frame.addStretch(1)
        title_frame.addWidget(lbl_status)
        layout.addLayout(title_frame)
        
        btn_frame = QHBoxLayout()
        fire_btn_style_red = """
            QPushButton {
                background-color: #e74c3c;
                color: white;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #ff6b5f;
                border: 2px solid #ffc4bd;
            }
            QPushButton:pressed {
                background-color: #c0392b;
            }
        """

        fire_btn_style_orange = """
            QPushButton {
                background-color: #f39c12;
                color: white;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #f5b041;
                border: 2px solid #fde3a7;
            }
            QPushButton:pressed {
                background-color: #d68910;
            }
        """

        fire_btn_style_green = """
            QPushButton {
                background-color: #27ae60;
                color: white;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #2ecc71;
                border: 2px solid #a9dfbf;
            }
            QPushButton:pressed {
                background-color: #1e8449;
            }
        """

        self.btn_restart = QPushButton("Firebird 재시작")
        self.btn_restart.setFixedSize(130, 45)
        self.btn_restart.setStyleSheet(fire_btn_style_red)
        self.btn_restart.clicked.connect(lambda: self.run_task('restart'))

        self.btn_repair = QPushButton("1,2 에러체크")
        self.btn_repair.setFixedSize(130, 45)
        self.btn_repair.setStyleSheet(fire_btn_style_orange)
        self.btn_repair.clicked.connect(lambda: self.run_task('repair'))

        self.btn_backup = QPushButton("5,6 에러복원")
        self.btn_backup.setFixedSize(130, 45)
        self.btn_backup.setStyleSheet(fire_btn_style_green)
        self.btn_backup.clicked.connect(lambda: self.run_task('backup_restore'))

        lbl_recovery_tip = QLabel(
            "복구 작업 전 Firebird 재시작을 먼저 진행하면 더 안정적으로 작업할 수 있습니다."
        )
        lbl_recovery_tip.setWordWrap(True)
        lbl_recovery_tip.setStyleSheet(
            "QLabel { color: #2c3e50; background: #eef6fc; border: 1px solid #b8d8ee; "
            "border-radius: 5px; padding: 7px 10px; font-size: 11px; font-weight: bold; }"
        )
        lbl_recovery_tip.setMinimumWidth(245)

        self.task_buttons = [self.btn_restart, self.btn_repair, self.btn_backup]
        btn_frame.addWidget(self.btn_restart)
        btn_frame.addWidget(self.btn_repair)
        btn_frame.addWidget(self.btn_backup)
        btn_frame.addSpacing(12)
        btn_frame.addWidget(lbl_recovery_tip, 1)
        layout.addLayout(btn_frame)
        
        group_log = QGroupBox("진행 로그")
        group_log.setStyleSheet("font-weight: bold;")
        log_layout = QVBoxLayout(group_log)
        self.log = KoreanTextEdit()
        self.log.setReadOnly(True)
        self.log.setStyleSheet("""
            QTextEdit { background: #1e293b; color: #ecfccb; border: 1px solid #333; border-radius: 5px; font-family: Consolas; font-size: 11px; }
            QScrollBar:vertical { border: none; background: #333; width: 10px; margin: 0px; border-radius: 5px; }
            QScrollBar::handle:vertical { background: #666; min-height: 20px; border-radius: 5px; }
        """)
        log_layout.addWidget(self.log)
        layout.addWidget(group_log)
        group_status = QGroupBox("Firebird 상태 모니터링")
        group_status.setStyleSheet("font-weight: bold; color: #2980b9;")
        status_layout = QGridLayout(group_status)
        self.status_labels = {}
        items = [("Firebird Server Service", "FirebirdServerDefaultInstance"), ("Firebird Guardian Service", "FirebirdGuardianDefaultInstance"), ("fbserver.exe Process", "fbserver.exe"), ("fbguard.exe Process", "fbguard.exe")]
        for i, (name, key) in enumerate(items):
            lbl_name = QLabel(f"• {name}")
            lbl_state = QLabel("확인 중...")
            lbl_state.setStyleSheet("color: gray;")
            status_layout.addWidget(lbl_name, i // 2, (i % 2) * 2)
            status_layout.addWidget(lbl_state, i // 2, (i % 2) * 2 + 1)
            self.status_labels[key] = lbl_state
        layout.addWidget(group_status)

    def log_msg(self, msg):
        self.log.append(f"[{datetime.datetime.now().strftime('%H:%M:%S')}] {msg}")
        self.log.verticalScrollBar().setValue(self.log.verticalScrollBar().maximum())
        # [Log Optimized] 파일 기록 제거 (Worker에서 필요시 기록함)
        
    def update_status_ui(self, status_dict):
        for key, state in status_dict.items():
            if key in self.status_labels:
                lbl = self.status_labels[key]
                if state == "RUNNING": lbl.setText("실행 중"); lbl.setStyleSheet("color: green; font-weight: bold;")
                else: lbl.setText("중지됨"); lbl.setStyleSheet("color: red; font-weight: bold;")
                
    def check_status(self):
        if self.task_worker and self.task_worker.isRunning():
            return
        if self.monitor_worker and self.monitor_worker.isRunning():
            return
            
        self.monitor_worker = FirebirdManagerWorker('check_status')
        self.monitor_worker.status_signal.connect(self.update_status_ui)
        self.monitor_worker.start()
        
    def on_task_finished(self, msg, msg_type):
        for button in self.task_buttons:
            button.setEnabled(True)
        self.timer_check.start(2000)
        
        title = "완료"
        icon = QMessageBox.Information
        if msg_type == "ERROR":
            title = "오류"
            icon = QMessageBox.Critical
        elif msg_type == "SUCCESS":
            title = "에러체크 완료" if "에러가 없습니다" in msg else "작업 완료"
            icon = QMessageBox.Information
        
        QMessageBox(icon, title, msg, QMessageBox.Ok, self).exec_()
        self.check_status()

    def run_task(self, task_type):
        if not self.gfix_path: QMessageBox.warning(self, "오류", "Firebird가 설치되지 않았거나 경로를 찾을 수 없습니다."); return
        
        if self.task_worker and self.task_worker.isRunning(): return
        
        if task_type == 'restart':
            reply = QMessageBox.question(self, "확인", "파이어버드 관련 프로세스와 서비스를\n강제로 재실행 합니다.\n\n계속 하시겠습니까?", QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if reply != QMessageBox.Yes: return

        self.timer_check.stop()
        for button in self.task_buttons:
            button.setEnabled(False)

        self.log.clear()
        self.task_worker = FirebirdManagerWorker(task_type, self.gfix_path, self.gbak_path)
        self.task_worker.log_signal.connect(self.log_msg)
        self.task_worker.finished_signal.connect(self.on_task_finished)
        self.task_worker.status_signal.connect(self.update_status_ui)
        self.task_worker.start()

# =============================================================================
# [New Feature: Simple Payment Panel]
# =============================================================================
class SimplePaymentPanel(QWidget):
    """DC_CODE 기능과 CM_TERMINAL 값을 간단히 조회·수정하는 내부 패널입니다."""

    def __init__(self):
        super().__init__()
        self.selected_function = None
        self.init_ui()

    def init_ui(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(14, 14, 14, 14)
        root.setSpacing(12)

        left_box = QGroupBox()
        left_box.setStyleSheet(
            "QGroupBox { border: 2px solid #3498db; border-radius: 9px; "
            "margin-top: 0px; background: #ffffff; }"
        )
        left_layout = QVBoxLayout(left_box)
        left_layout.setContentsMargins(12, 12, 12, 12)
        left_layout.setSpacing(8)

        left_header = QHBoxLayout()
        left_title = QLabel("기능 목록")
        left_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #2980b9;")
        self.btn_refresh = QPushButton("새로고침")
        self.btn_refresh.setFixedSize(90, 32)
        self.btn_refresh.setStyleSheet(
            "QPushButton { background:#3498db; color:white; font-weight:bold; "
            "border-radius:5px; } QPushButton:hover { background:#2980b9; }"
        )
        self.btn_refresh.clicked.connect(lambda: self.load_functions())
        left_header.addWidget(left_title)
        left_header.addStretch(1)
        left_header.addWidget(self.btn_refresh)
        left_layout.addLayout(left_header)

        self.function_list = QListWidget()
        self.function_list.setStyleSheet("""
            QListWidget {
                background: #ffffff;
                border: 1px solid #bdc3c7;
                border-radius: 6px;
                padding: 4px;
                font-size: 13px;
                outline: none;
            }
            QListWidget::item {
                min-height: 34px;
                padding: 4px 8px;
                border-bottom: 1px solid #ecf0f1;
            }
            QListWidget::item:selected {
                background: #3498db;
                color: white;
                font-weight: bold;
                border-radius: 4px;
            }
            QScrollBar:vertical {
                border: none;
                background: #f5f5f5;
                width: 10px;
                margin: 0px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background: #bdc3c7;
                min-height: 24px;
                border-radius: 5px;
            }
        """)
        self.function_list.currentItemChanged.connect(self.on_function_selected)
        left_layout.addWidget(self.function_list)

        right_box = QGroupBox("값 입력")
        right_box.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                font-size: 14px;
                color: #2c3e50;
                border: 2px solid #e67e22;
                border-radius: 9px;
                margin-top: 10px;
                padding-top: 10px;
                background: #ffffff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 5px;
            }
        """)
        right_layout = QVBoxLayout(right_box)
        right_layout.setContentsMargins(18, 22, 18, 18)
        right_layout.setSpacing(12)

        name_label = QLabel("선택한 기능명")
        name_label.setStyleSheet("font-size: 13px; font-weight: bold; color: #2c3e50;")
        self.function_name = KoreanLineEdit()
        self.function_name.setReadOnly(True)
        self.function_name.setMinimumHeight(38)
        self.function_name.setStyleSheet(
            "background:#f5f6fa; border:1px solid #bdc3c7; border-radius:6px; "
            "padding:6px; font-size:14px; font-weight:bold; color:#2c3e50;"
        )

        value_label = QLabel("값 입력")
        value_label.setStyleSheet("font-size: 13px; font-weight: bold; color: #2c3e50;")
        self.value_edit = KoreanLineEdit()
        self.value_edit.setMinimumHeight(40)
        self.value_edit.setStyleSheet(
            "background:white; border:2px solid #3498db; border-radius:6px; "
            "padding:7px; font-size:14px; color:#2c3e50;"
        )

        self.btn_save = QPushButton("저장")
        self.btn_save.setFixedSize(140, 44)
        self.btn_save.setStyleSheet("""
            QPushButton {
                background-color: #e67e22;
                color: white;
                font-weight: bold;
                font-size: 15px;
                border-radius: 6px;
            }
            QPushButton:hover { background-color: #d35400; }
            QPushButton:pressed { background-color: #cf6d1b; }
            QPushButton:disabled { background-color: #95a5a6; color: #ecf0f1; }
        """)
        self.btn_save.clicked.connect(self.save_selected_function)

        right_layout.addWidget(name_label)
        right_layout.addWidget(self.function_name)
        right_layout.addSpacing(10)
        right_layout.addWidget(value_label)
        right_layout.addWidget(self.value_edit)
        right_layout.addStretch(1)
        right_layout.addWidget(self.btn_save, 0, Qt.AlignRight)

        root.addWidget(left_box, 2)
        root.addWidget(right_box, 3)
        self.set_detail_enabled(False)

    def set_detail_enabled(self, enabled):
        self.value_edit.setEnabled(enabled)
        self.btn_save.setEnabled(enabled)
        if not enabled:
            self.function_name.clear()
            self.value_edit.clear()

    def decode_db_text(self, value):
        """기존 수동 디코딩 흐름을 사용하면서 WIN1252/CP949 혼용도 보정합니다."""
        text = manual_decode(value)
        if text is None:
            return ""

        text = str(text)
        try:
            return text.encode('cp1252').decode('cp949', errors='replace').strip()
        except:
            return text.strip()

    def encode_db_text(self, value):
        """기존 manual_encode() 결과를 firebirdsql WIN1252 문자열 형식에 맞춥니다."""
        encoded = manual_encode(value)
        if encoded is None:
            return None
        if isinstance(encoded, bytes):
            try:
                return encoded.decode('cp1252')
            except:
                return encoded.decode('cp1252', errors='replace')
        return encoded

    def normalize_seq(self, value):
        """숫자형 DC_SEQ를 CM_TERMINAL.TTYPE과 비교할 문자열로 변환합니다."""
        if value is None:
            return ""

        if isinstance(value, decimal.Decimal):
            if value == value.to_integral_value():
                return str(int(value))
            return format(value, 'f').rstrip('0').rstrip('.')

        if isinstance(value, float) and value.is_integer():
            return str(int(value))

        text = manual_decode(value).strip()
        if re.match(r'^-?\d+\.0+$', text):
            return text.split('.', 1)[0]
        return text

    def current_key(self):
        if not self.selected_function:
            return None
        return (
            self.selected_function.get('dcgrp_cd', ''),
            self.selected_function.get('dc_cd', '')
        )

    def function_name_sort_key(self, data):
        """
        기능명 표시 순서:
        1) 한글 가나다순
        2) 숫자 자연순(2가 10보다 먼저)
        3) 영문 ABC 순
        4) 그 밖의 문자
        """
        name = unicodedata.normalize('NFKC', str(data.get('dc_nm', '') or '')).strip()
        first = name[:1]

        if first and ('가' <= first <= '힣' or 'ㄱ' <= first <= 'ㅎ' or 'ㅏ' <= first <= 'ㅣ'):
            group = 0
        elif first.isdigit():
            group = 1
        elif first and (('A' <= first <= 'Z') or ('a' <= first <= 'z')):
            group = 2
        else:
            group = 3

        parts = re.split(r'(\d+)', name.casefold())
        natural_parts = []
        for part in parts:
            if part.isdigit():
                natural_parts.append((0, int(part)))
            else:
                natural_parts.append((1, part))

        return (group, natural_parts, data.get('dc_cd', ''))

    def load_functions(self, select_key=None):
        if select_key is None:
            select_key = self.current_key()

        con, cur = get_safe_db_connection()
        if not con:
            self.function_list.clear()
            self.selected_function = None
            self.set_detail_enabled(False)
            QMessageBox.critical(self, "오류", get_db_connection_failure_message())
            write_debug("[SimplePayment] Function list load failed: DB connection", force=True)
            return

        rows = []
        error_msg = None
        try:
            cur.execute(
                """
                SELECT DCGRP_CD, DC_CD, DC_SEQ, DC_NM, USE_YN, SEND_YN
                  FROM DC_CODE
                 WHERE DCGRP_CD = ?
                 ORDER BY DC_CD
                """,
                ('0001',)
            )
            rows = cur.fetchall()
        except Exception as e:
            error_msg = safe_err_msg(e)
            write_debug(f"[SimplePayment] Function list load error: {error_msg}", force=True)
        finally:
            try:
                con.close()
            except:
                pass

        if error_msg:
            self.function_list.clear()
            self.selected_function = None
            self.set_detail_enabled(False)
            QMessageBox.critical(self, "오류", f"기능 목록을 불러오지 못했습니다.\n\n{error_msg}")
            return

        function_rows = []
        for row in rows:
            function_rows.append({
                'dcgrp_cd': self.decode_db_text(row[0]),
                'dc_cd': self.decode_db_text(row[1]),
                'dc_seq': self.normalize_seq(row[2]),
                'dc_nm': self.decode_db_text(row[3]),
                'use_yn': self.decode_db_text(row[4]),
                'send_yn': self.decode_db_text(row[5]),
            })

        function_rows.sort(key=self.function_name_sort_key)

        self.function_list.blockSignals(True)
        self.function_list.clear()
        self.selected_function = None
        target_row = -1

        for index, data in enumerate(function_rows):
            item = QListWidgetItem(data['dc_nm'])
            item.setData(Qt.UserRole, data)
            self.function_list.addItem(item)

            if select_key and (data['dcgrp_cd'], data['dc_cd']) == select_key:
                target_row = index

        self.function_list.blockSignals(False)

        if self.function_list.count() == 0:
            self.set_detail_enabled(False)
            return

        if target_row < 0:
            target_row = 0
        self.function_list.setCurrentRow(target_row)

    def on_function_selected(self, current, previous=None):
        if current is None:
            self.selected_function = None
            self.set_detail_enabled(False)
            return

        data = current.data(Qt.UserRole)
        if not isinstance(data, dict):
            self.selected_function = None
            self.set_detail_enabled(False)
            return

        self.selected_function = data
        self.function_name.setText(data.get('dc_nm', ''))
        self.set_detail_enabled(True)
        self.load_selected_value()

    def load_selected_value(self):
        if not self.selected_function:
            return

        ttype = self.selected_function.get('dc_seq', '')
        if not ttype:
            self.value_edit.clear()
            return

        con, cur = get_safe_db_connection()
        if not con:
            self.value_edit.clear()
            QMessageBox.critical(self, "오류", get_db_connection_failure_message())
            return

        terminal_value = ""
        error_msg = None
        try:
            cur.execute(
                "SELECT FIRST 1 TERMINAL_CD FROM CM_TERMINAL WHERE TTYPE = ?",
                (self.encode_db_text(ttype),)
            )
            row = cur.fetchone()
            if row:
                terminal_value = self.decode_db_text(row[0])
        except Exception as e:
            error_msg = safe_err_msg(e)
            write_debug(
                f"[SimplePayment] Value load error ({self.selected_function.get('dc_nm', '')}): {error_msg}",
                force=True
            )
        finally:
            try:
                con.close()
            except:
                pass

        if error_msg:
            self.value_edit.clear()
            QMessageBox.critical(self, "오류", f"등록값을 불러오지 못했습니다.\n\n{error_msg}")
            return

        self.value_edit.setText(terminal_value)
        self.value_edit.setCursorPosition(0)

    def save_selected_function(self):
        if not self.selected_function:
            QMessageBox.warning(self, "알림", "기능을 먼저 선택하세요.")
            return

        input_value = self.value_edit.text().strip()
        function_name = self.selected_function.get('dc_nm', '')
        if not self.selected_function.get('dc_seq', ''):
            QMessageBox.warning(self, "알림", "선택한 기능의 DC_SEQ 값이 없어 저장할 수 없습니다.")
            return

        if input_value:
            confirm_text = "선택한 기능의 값을 저장하고 사용 상태로 변경하시겠습니까?"
            action_text = "활성화 및 값 저장"
        else:
            confirm_text = (
                "입력값이 비어 있습니다. 선택한 기능을 미사용으로 변경하고 "
                "등록정보를 삭제하시겠습니까?"
            )
            action_text = "비활성화 및 등록정보 삭제"

        reply = QMessageBox.question(
            self,
            "간편결제 저장 확인",
            confirm_text,
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return

        selected_key = self.current_key()
        group_cd = self.encode_db_text(self.selected_function.get('dcgrp_cd', ''))
        dc_cd = self.encode_db_text(self.selected_function.get('dc_cd', ''))
        ttype = self.encode_db_text(self.selected_function.get('dc_seq', ''))

        con, cur = get_safe_db_connection()
        if not con:
            QMessageBox.critical(self, "오류", get_db_connection_failure_message())
            write_debug(f"[SimplePayment] {function_name}: DB connection failed", force=True)
            return

        success = False
        error_msg = None
        try:
            if input_value:
                terminal_cd = self.encode_db_text(input_value)

                cur.execute(
                    """
                    UPDATE DC_CODE
                       SET USE_YN = 'Y',
                           SEND_YN = 'N'
                     WHERE DCGRP_CD = ?
                       AND DC_CD = ?
                    """,
                    (group_cd, dc_cd)
                )

                if cur.rowcount == 0:
                    raise Exception("선택한 간편결제 기능의 DC_CODE 행을 찾지 못했습니다.")

                cur.execute(
                    "SELECT COUNT(*) FROM CM_TERMINAL WHERE TTYPE = ?",
                    (ttype,)
                )
                count_row = cur.fetchone()
                terminal_count = int(count_row[0]) if count_row and count_row[0] is not None else 0

                if terminal_count > 0:
                    cur.execute(
                        """
                        UPDATE CM_TERMINAL
                           SET TERMINAL_CD = ?,
                               SEND_YN = 'N'
                         WHERE TTYPE = ?
                        """,
                        (terminal_cd, ttype)
                    )
                else:
                    cur.execute(
                        """
                        INSERT INTO CM_TERMINAL (TTYPE, TERMINAL_CD, SEND_YN)
                        VALUES (?, ?, 'N')
                        """,
                        (ttype, terminal_cd)
                    )
            else:
                cur.execute(
                    """
                    UPDATE DC_CODE
                       SET USE_YN = 'N',
                           SEND_YN = 'N'
                     WHERE DCGRP_CD = ?
                       AND DC_CD = ?
                    """,
                    (group_cd, dc_cd)
                )
                if cur.rowcount == 0:
                    raise Exception("선택한 간편결제 기능의 DC_CODE 행을 찾지 못했습니다.")
                cur.execute(
                    "DELETE FROM CM_TERMINAL WHERE TTYPE = ?",
                    (ttype,)
                )

            con.commit()
            success = True
            write_debug(
                f"[SimplePayment] {function_name}: {action_text} success",
                force=True
            )

        except Exception as e:
            try:
                con.rollback()
            except:
                pass
            error_msg = safe_err_msg(e)
            write_debug(
                f"[SimplePayment] {function_name}: {action_text} error: {error_msg}",
                force=True
            )
        finally:
            try:
                con.close()
            except:
                pass

        if not success:
            QMessageBox.critical(
                self,
                "오류",
                f"간편결제 저장 중 오류가 발생하여 전체 작업을 취소했습니다.\n\n{error_msg}"
            )
            return

        QMessageBox.information(self, "완료", f"{function_name} 기능의 저장이 완료되었습니다.")
        self.load_functions(select_key=selected_key)


# =============================================================================
# [Internal Feature: Windows Registration Clear]
# =============================================================================
class RegistryClearPanel(QWidget):
    REG_PATH = r"SOFTWARE\CompanyName\ProgramName\Default"

    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        title = QLabel("Windows 인증 클리어")
        title.setStyleSheet("font-size:18px; font-weight:bold; color:#c0392b;")
        layout.addWidget(title)

        desc = QLabel(
            "기존 Clear.exe와 동일하게 Windows 32비트 레지스트리의 인증 키 전체를 삭제합니다.\n"
            "처리 후 POS 프로그램에서 재인증이 필요할 수 있습니다."
        )
        desc.setWordWrap(True)
        desc.setStyleSheet("font-size:13px; color:#555; line-height:150%;")
        layout.addWidget(desc)

        status_box = QGroupBox("현재 인증 상태")
        status_box.setStyleSheet(
            "QGroupBox{font-weight:bold; font-size:13px; border:2px solid #3498db; "
            "border-radius:8px; margin-top:10px;} "
            "QGroupBox::title{subcontrol-origin:margin; left:10px;}"
        )
        status_layout = QGridLayout(status_box)
        status_layout.addWidget(QLabel("레지스트리 키:"), 0, 0)
        self.key_status = QLabel("확인 중...")
        self.key_status.setTextInteractionFlags(Qt.TextSelectableByMouse)
        status_layout.addWidget(self.key_status, 0, 1)
        status_layout.addWidget(QLabel("인증 인덱스(SC):"), 1, 0)
        self.sc_status = QLabel("확인 중...")
        self.sc_status.setTextInteractionFlags(Qt.TextSelectableByMouse)
        status_layout.addWidget(self.sc_status, 1, 1)
        layout.addWidget(status_box)

        self.log = KoreanTextEdit()
        self.log.setReadOnly(True)
        self.log.setStyleSheet(
            "QTextEdit{background:#fdfdfd; border:1px solid #bdc3c7; border-radius:6px; "
            "padding:8px; font-size:12px;}"
        )
        layout.addWidget(self.log, 1)

        button_row = QHBoxLayout()
        self.btn_refresh = QPushButton("상태 새로고침")
        self.btn_refresh.setFixedSize(150, 42)
        self.btn_refresh.setStyleSheet(
            "QPushButton{background:#3498db; color:white; font-weight:bold; border-radius:6px; padding:8px;}"
            "QPushButton:hover{background:#2980b9;}"
        )
        self.btn_refresh.clicked.connect(self.refresh_status)

        self.btn_clear = QPushButton("인증 클리어")
        self.btn_clear.setFixedSize(150, 42)
        self.btn_clear.setStyleSheet(
            "QPushButton{background:#c0392b; color:white; font-weight:bold; border-radius:6px; padding:8px;}"
            "QPushButton:hover{background:#e74c3c;}"
        )
        self.btn_clear.clicked.connect(self.clear_registration)
        button_row.addStretch(1)
        button_row.addWidget(self.btn_refresh)
        button_row.addWidget(self.btn_clear)
        button_row.addStretch(1)
        layout.addLayout(button_row)

    def log_msg(self, message, error=False):
        color = "#c0392b" if error else "#2c3e50"
        now = datetime.datetime.now().strftime("%H:%M:%S")
        self.log.append(f'<span style="color:{color};">[{now}] {message}</span>')
        self.log.verticalScrollBar().setValue(self.log.verticalScrollBar().maximum())
        write_debug(f"[RegistryClear] {message}", force=error)

    def _open_key(self, access):
        return winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            self.REG_PATH,
            0,
            access | winreg.KEY_WOW64_32KEY
        )

    def refresh_status(self):
        exists = False
        sc_value = "값 없음"
        try:
            key = self._open_key(winreg.KEY_READ)
            exists = True
            try:
                value, _ = winreg.QueryValueEx(key, "SC")
                sc_value = str(value) if value is not None else "값 없음"
            except FileNotFoundError:
                sc_value = "값 없음"
            finally:
                winreg.CloseKey(key)
        except FileNotFoundError:
            exists = False
        except Exception as e:
            self.key_status.setText("확인 실패")
            self.key_status.setStyleSheet("color:#c0392b; font-weight:bold;")
            self.sc_status.setText("확인 실패")
            self.log_msg(f"레지스트리 상태 확인 실패: {safe_err_msg(e)}", True)
            return

        if exists:
            self.key_status.setText("등록됨")
            self.key_status.setStyleSheet("color:#27ae60; font-weight:bold;")
        else:
            self.key_status.setText("등록 키 없음")
            self.key_status.setStyleSheet("color:#7f8c8d; font-weight:bold;")
        self.sc_status.setText(sc_value)
        self.log_msg("Windows 인증 상태를 새로고침했습니다.")

    def _delete_key_tree(self, root, sub_key, view_flag):
        try:
            key = winreg.OpenKey(root, sub_key, 0, winreg.KEY_READ | winreg.KEY_WRITE | view_flag)
        except FileNotFoundError:
            return False

        child_names = []
        index = 0
        try:
            while True:
                try:
                    child_names.append(winreg.EnumKey(key, index))
                    index += 1
                except OSError:
                    break
        finally:
            winreg.CloseKey(key)

        for child in child_names:
            self._delete_key_tree(root, sub_key + "\\" + child, view_flag)

        if hasattr(winreg, "DeleteKeyEx"):
            winreg.DeleteKeyEx(root, sub_key, view_flag, 0)
        else:
            key = winreg.OpenKey(root, sub_key, 0, winreg.KEY_WRITE | view_flag)
            winreg.CloseKey(key)
            winreg.DeleteKey(root, sub_key)
        return True

    def clear_registration(self):
        reply = QMessageBox.warning(
            self,
            "인증 클리어 확인",
            "Windows에 저장된 POS 인증 레지스트리 키 전체를 삭제합니다.\n"
            "삭제 후 POS 프로그램에서 재인증이 필요할 수 있습니다.\n\n"
            "계속 진행하시겠습니까?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return

        try:
            deleted = self._delete_key_tree(
                winreg.HKEY_LOCAL_MACHINE,
                self.REG_PATH,
                winreg.KEY_WOW64_32KEY
            )
            if deleted:
                self.log_msg("Windows 인증 레지스트리 키를 삭제했습니다.")
                QMessageBox.information(self, "완료", "Windows 인증 클리어가 완료되었습니다.")
            else:
                self.log_msg("삭제할 Windows 인증 레지스트리 키가 없습니다.")
                QMessageBox.information(self, "알림", "삭제할 인증정보가 없습니다.")
        except PermissionError:
            msg = "레지스트리 삭제 권한이 없습니다. 프로그램을 관리자 권한으로 실행하세요."
            self.log_msg(msg, True)
            QMessageBox.critical(self, "권한 오류", msg)
        except Exception as e:
            msg = safe_err_msg(e)
            self.log_msg(f"인증 클리어 실패: {msg}", True)
            QMessageBox.critical(self, "오류", f"인증 클리어 중 오류가 발생했습니다.\n\n{msg}")
        finally:
            self.refresh_status()


# =============================================================================
# [Internal Feature: Independent Admin Tools]
# 구형 '상품별인쇄설정 누락' 기능은 의도적으로 포함하지 않습니다.
# 최신 기능은 메인 화면의 DeviceLinkRecoveryWorker에서 제공합니다.
# =============================================================================
class AdminToolsPanel(QWidget):
    DATE_TABLES_WITH_TIMESTAMP = [
        ("OS_ORDER", "UPD_DT"),
        ("OS_ORDER_H", "UPD_DT"),
        ("OS_ORDER_SETITEM", "UPD_DT"),
        ("OS_PAY", "UPD_DT"),
        ("CS_MASTER", "UPD_DT"),
        ("CS_BALANCE", "UPD_DT"),
        ("MS_POINT_DETAIL", "UPD_DT"),
        ("OS_ASSOCIATES", "UPD_DT"),
        ("OS_FISHING_GAME", "UPD_DT"),
        ("OS_MOBILE_PAY", "UPD_DT"),
        ("OS_TAXPAY", "UPD_DT"),
        ("OS_ETC_INWON", "UPD_DT"),
        ("OS_ETC_INWON_PAY", "UPD_DT"),
        ("OS_INWON_DETAIL", "UPD_DT"),
        ("OS_LSTICKET_APV_BARCODE", "UPD_DT"),
        ("OS_LSTICKET_APV_DETAIL", "UPD_DT"),
        ("OS_LSTICKET_APV_HEAD", "UPD_DT"),
        ("OS_ORDER_TBL_SEQ", "REG_DT"),
    ]

    DATE_TABLES_WITHOUT_TIMESTAMP = ["OS_PAY_INFO"]

    MULTI_DATE_CHILD_TABLES = [
        "OS_PAY_INFO",
        "OS_ORDER",
        "OS_ORDER_H",
        "OS_ORDER_TBL_SEQ",
        "OS_LSTICKET_APV_HEAD",
        "OS_LSTICKET_APV_DETAIL",
        "OS_LSTICKET_APV_BARCODE",
        "OS_INWON_DETAIL",
        "OS_ETC_INWON_PAY",
        "OS_ETC_INWON",
    ]

    def __init__(self):
        super().__init__()
        self._transaction_running = False
        self.loaded_once = False
        self.init_ui()

    def init_ui(self):
        root = QVBoxLayout(self)
        # 상단 기능버튼 4개 행과 함께 표시되므로 관리자 패널 내부 여백을 과도하게 쓰지 않습니다.
        root.setContentsMargins(10, 8, 10, 8)
        root.setSpacing(6)

        header_box = QFrame()
        header_box.setStyleSheet(
            "QFrame{background:#f7f9fb; border:1px solid #d5dce3; "
            "border-radius:7px;}"
        )
        header_layout = QVBoxLayout(header_box)
        header_layout.setContentsMargins(10, 6, 10, 6)
        header_layout.setSpacing(1)

        self.feature_title_label = QLabel("")
        self.feature_title_label.setStyleSheet(
            "font-size:16px; font-weight:bold; color:#2c3e50; border:none;"
        )
        self.feature_desc_label = QLabel("")
        self.feature_desc_label.setWordWrap(True)
        self.feature_desc_label.setStyleSheet(
            "font-size:11px; color:#606f7b; border:none;"
        )
        header_layout.addWidget(self.feature_title_label)
        header_layout.addWidget(self.feature_desc_label)
        root.addWidget(header_box)

        self.feature_stack = QStackedWidget()
        self.feature_stack.setStyleSheet(
            "QStackedWidget{background:#ffffff; border:1px solid #bdc3c7; "
            "border-radius:7px;}"
        )

        self.feature_specs = [
            ("payment_mode", self.build_payment_mode_tab(), "선후불 변경",
             "POS 번호를 선택하고 선불제 또는 후불제로 변경합니다."),
            ("group_cancel", self.build_group_cancel_tab(), "그룹 강제취소",
             "그룹 설정이 비정상적으로 남은 테이블을 검색하고 강제로 해제합니다."),
            ("table_unlock", self.build_table_unlock_tab(), "테이블 락 제거",
             "OS_TABLE_LOCK에 남은 전체 테이블 락을 해제합니다."),
            ("kiosk_cleanup", self.build_kiosk_cleanup_tab(), "키오스크 키맵 정리",
             "잘못 연결되거나 중복된 키오스크 키맵 데이터를 정리합니다."),
            ("sales_date", self.build_sales_date_tab(), "매출일자 변경",
             "관련 매출 테이블의 영업일자를 한 트랜잭션으로 변경합니다."),
        ]
        self.feature_index = {}
        self.feature_meta = {}
        for index, (key, page, title, description) in enumerate(self.feature_specs):
            self.feature_index[key] = index
            self.feature_meta[key] = (title, description)
            self.feature_stack.addWidget(page)

        root.addWidget(self.feature_stack, 1)

        self.log = KoreanTextEdit()
        self.log.setReadOnly(True)
        # 로그는 유지하되 기능 화면을 가리지 않도록 높이를 제한하고 내부 스크롤을 사용합니다.
        self.log.setMinimumHeight(48)
        self.log.setMaximumHeight(62)
        self.log.setStyleSheet(
            "QTextEdit{background:#fdfdfd; border:1px solid #bdc3c7; border-radius:6px; "
            "padding:7px; font-size:11px;}"
        )
        root.addWidget(self.log)

        self.current_feature_key = "payment_mode"
        self.show_feature("payment_mode", load_data=False)

    def show_feature(self, feature_key, load_data=True):
        if feature_key not in self.feature_index:
            feature_key = "payment_mode"

        self.current_feature_key = feature_key
        self.feature_stack.setCurrentIndex(self.feature_index[feature_key])
        title, description = self.feature_meta[feature_key]
        self.feature_title_label.setText(title)
        self.feature_desc_label.setText(description)

        if load_data and feature_key == "payment_mode":
            self.load_pos_list()

    def recommended_size(self):
        # 768px 세로 해상도에서도 작업표시줄을 침범하지 않는 범위에서
        # 선후불 상태표시와 하단 안내문이 잘리지 않도록 관리자 화면 높이를 확보합니다.
        if self.current_feature_key == "group_cancel":
            return MAIN_WINDOW_WIDTH, 710
        if self.current_feature_key == "sales_date":
            return MAIN_WINDOW_WIDTH, 675
        if self.current_feature_key == "payment_mode":
            return MAIN_WINDOW_WIDTH, 710
        return MAIN_WINDOW_WIDTH, 700

    def primary_button_style(self, danger=False):
        color = "#c0392b" if danger else "#e67e22"
        hover = "#e74c3c" if danger else "#d35400"
        return (
            f"QPushButton{{background:{color}; color:white; font-weight:bold; "
            "border-radius:6px; padding:8px; min-height:28px;}}"
            f"QPushButton:hover{{background:{hover};}}"
        )

    def build_payment_mode_tab(self):
        page = QWidget()
        root = QVBoxLayout(page)
        root.setContentsMargins(10, 8, 10, 6)
        root.setSpacing(6)

        content = QHBoxLayout()
        content.setSpacing(14)

        pos_box = QGroupBox("POS 선택")
        pos_box.setMinimumWidth(220)
        pos_box.setMaximumWidth(285)
        pos_box.setStyleSheet(
            "QGroupBox{font-size:15px; font-weight:bold; border:1px solid #b8c2cc; "
            "border-radius:5px; margin-top:10px;} "
            "QGroupBox::title{subcontrol-origin:margin; left:8px; padding:0 4px;}"
        )
        pos_layout = QVBoxLayout(pos_box)
        pos_layout.setContentsMargins(8, 16, 8, 8)
        self.pos_list = QListWidget()
        self.pos_list.setMinimumHeight(210)
        self.pos_list.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.pos_list.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.pos_list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.pos_list.setStyleSheet(
            "QListWidget{background:white; border:1px solid #95a5a6; "
            "font-size:14px; padding:3px;} "
            "QListWidget::item{min-height:27px; padding-left:5px;} "
            "QListWidget::item:selected{background:#3498db; color:white;}"
        )
        self.pos_list.currentItemChanged.connect(self.load_selected_pos_mode)
        pos_layout.addWidget(self.pos_list, 1)

        option_box = QWidget()
        option_box.setMinimumWidth(190)
        option_box.setMaximumWidth(235)
        option_layout = QVBoxLayout(option_box)
        option_layout.setContentsMargins(0, 17, 0, 0)
        option_layout.setSpacing(7)
        self.radio_prepaid = QRadioButton("선불제")
        self.radio_postpaid = QRadioButton("후불제")
        self.radio_abnormal = QRadioButton("비정상 설정")
        self.radio_abnormal.setEnabled(False)
        for radio in (self.radio_prepaid, self.radio_postpaid):
            radio.setStyleSheet("font-size:14px; color:#111;")
            radio.setMinimumHeight(24)
        self.radio_abnormal.setStyleSheet(
            "QRadioButton:disabled{font-size:14px; color:#c0392b; font-weight:bold;}"
        )
        self.radio_abnormal.setMinimumHeight(24)
        option_layout.addWidget(self.radio_prepaid)
        option_layout.addWidget(self.radio_postpaid)
        option_layout.addWidget(self.radio_abnormal)

        self.mode_status_label = QLabel("현재 설정: POS를 선택하세요.")
        self.mode_status_label.setWordWrap(True)
        self.mode_status_label.setMinimumHeight(42)
        self.mode_status_label.setMaximumHeight(64)
        self.mode_status_label.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        self.mode_status_label.setStyleSheet(
            "background:#f4f6f7; color:#566573; border:1px solid #d5d8dc; "
            "border-radius:5px; padding:5px; font-size:11px;"
        )
        option_layout.addWidget(self.mode_status_label)
        option_layout.addStretch(1)

        action_box = QWidget()
        action_box.setMinimumWidth(135)
        action_layout = QVBoxLayout(action_box)
        action_layout.setContentsMargins(0, 20, 0, 0)
        action_layout.setSpacing(10)

        self.btn_payment_apply = QPushButton("변경")
        self.btn_payment_apply.setFixedSize(90, 48)
        self.btn_payment_apply.setStyleSheet(self.primary_button_style(True))
        self.btn_payment_apply.clicked.connect(self.apply_payment_mode)

        # 새로고침은 변경 버튼 바로 아래에 배치하여 상태표시와 겹치지 않게 합니다.
        btn_refresh = QPushButton("새로고침")
        btn_refresh.setFixedSize(100, 36)
        btn_refresh.setStyleSheet(self.primary_button_style(False))
        btn_refresh.clicked.connect(self.load_pos_list)

        action_layout.addWidget(self.btn_payment_apply, 0, Qt.AlignHCenter)
        action_layout.addWidget(btn_refresh, 0, Qt.AlignHCenter)
        action_layout.addStretch(1)

        content.addWidget(pos_box, 3)
        content.addWidget(option_box, 2)
        content.addWidget(action_box, 0)
        root.addLayout(content, 1)

        # 빈 줄을 제거하고 글자 크기/여백을 줄여 안내문을 화면 맨 아래에 안정적으로 표시합니다.
        warning = QLabel(
            "1. 포스 프로그램 종료 후 사용하세요.\n"
            "2. 반드시 메인포스에서 사용하세요."
        )
        warning.setWordWrap(False)
        warning.setMinimumHeight(34)
        warning.setMaximumHeight(38)
        warning.setStyleSheet(
            "color:#e60000; font-size:12px; font-weight:bold; padding:0 4px 1px 4px;"
        )
        root.addWidget(warning, 0, Qt.AlignBottom)
        return page

    def build_group_cancel_tab(self):
        page = QWidget()
        root = QVBoxLayout(page)
        root.setContentsMargins(10, 8, 10, 6)
        root.setSpacing(6)

        content = QHBoxLayout()
        content.setSpacing(14)

        list_box = QGroupBox("그룹 테이블")
        list_box.setStyleSheet(
            "QGroupBox{font-size:16px; font-weight:bold; border:1px solid #b8c2cc; "
            "border-radius:5px; margin-top:10px;} "
            "QGroupBox::title{subcontrol-origin:margin; left:8px; padding:0 4px;}"
        )
        list_layout = QVBoxLayout(list_box)
        list_layout.setContentsMargins(8, 16, 8, 8)
        self.group_table_list = QListWidget()
        self.group_table_list.setMinimumSize(320, 220)
        self.group_table_list.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.group_table_list.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.group_table_list.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.group_table_list.setStyleSheet(
            "QListWidget{background:white; border:1px solid #95a5a6; "
            "font-size:13px; padding:3px;} "
            "QListWidget::item{min-height:29px; padding-left:5px;} "
            "QListWidget::item:selected{background:#3498db; color:white;}"
        )
        list_layout.addWidget(self.group_table_list, 1)

        action_box = QWidget()
        action_box.setMinimumWidth(165)
        action_layout = QVBoxLayout(action_box)
        action_layout.setContentsMargins(0, 22, 0, 0)
        btn_search = QPushButton("검색")
        btn_search.setFixedSize(110, 42)
        btn_search.setStyleSheet(self.primary_button_style(False))
        btn_search.clicked.connect(self.load_group_tables)
        btn_cancel_group = QPushButton("강제그룹취소")
        btn_cancel_group.setFixedSize(140, 42)
        btn_cancel_group.setStyleSheet(self.primary_button_style(True))
        btn_cancel_group.clicked.connect(self.force_group_cancel)
        action_layout.addWidget(btn_search, 0, Qt.AlignHCenter)
        action_layout.addStretch(1)
        action_layout.addWidget(btn_cancel_group, 0, Qt.AlignHCenter)

        content.addWidget(list_box, 1)
        content.addWidget(action_box)
        content.addStretch(1)
        root.addLayout(content, 1)

        warning = QLabel(
            "1. 포스 프로그램 종료 후 사용하세요.\n"
            "2. 반드시 메인포스에서 사용하세요."
        )
        warning.setWordWrap(False)
        warning.setMinimumHeight(34)
        warning.setMaximumHeight(38)
        warning.setStyleSheet(
            "color:#e60000; font-size:12px; font-weight:bold; padding:0 4px 1px 4px;"
        )
        root.addWidget(warning, 0, Qt.AlignBottom)
        return page

    def build_table_unlock_tab(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        info = QLabel(
            "OS_TABLE_LOCK의 임시 9999 테이블을 제거하고, 남아 있는 전체 테이블 락을 해제합니다."
        )
        info.setWordWrap(True)
        info.setStyleSheet("font-size:13px; color:#555;")
        layout.addWidget(info)
        layout.addStretch(1)
        btn = QPushButton("전체 테이블 락 제거")
        btn.setFixedSize(220, 46)
        btn.setStyleSheet(self.primary_button_style(True))
        btn.clicked.connect(self.unlock_all_tables)
        layout.addWidget(btn, 0, Qt.AlignHCenter)
        return page

    def build_kiosk_cleanup_tab(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        info = QLabel(
            "PI_KIOSK_C_SET의 잘못 연결된 세트상품 항목과 중복 일반상품 키맵을 정리합니다.\n"
            "중복 정리 시 이미지가 없는 행을 우선 삭제하고 최종적으로 상품별 1건만 남깁니다."
        )
        info.setWordWrap(True)
        info.setStyleSheet("font-size:13px; color:#555;")
        layout.addWidget(info)
        layout.addStretch(1)
        btn = QPushButton("키맵이상 정리")
        btn.setFixedSize(170, 46)
        btn.setStyleSheet(self.primary_button_style(True))
        btn.clicked.connect(self.cleanup_kiosk_keymap)
        layout.addWidget(btn, 0, Qt.AlignHCenter)
        return page

    def build_sales_date_tab(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(8)

        warning = QLabel(
            "POS 프로그램을 종료하고 DB 백업 후 진행하세요. 날짜 변경은 관련 테이블을 하나의 트랜잭션으로 처리합니다."
        )
        warning.setWordWrap(True)
        warning.setStyleSheet(
            "background:#fff3cd; color:#856404; border:1px solid #ffeeba; "
            "border-radius:5px; padding:8px; font-weight:bold;"
        )
        layout.addWidget(warning)

        mode_row = QHBoxLayout()
        self.radio_single_date = QRadioButton("지정된 날짜 변경")
        self.radio_multi_date = QRadioButton("다중 날짜 자동보정")
        self.radio_single_date.setChecked(True)
        mode_row.addWidget(self.radio_single_date)
        mode_row.addWidget(self.radio_multi_date)
        mode_row.addStretch(1)
        layout.addLayout(mode_row)

        date_row = QHBoxLayout()
        date_row.setSpacing(10)
        self.date_from = StyledDateEdit()
        self.date_to = StyledDateEdit()
        self.lbl_date_from = QLabel("기존 날짜:")
        self.lbl_date_to = QLabel("변경 날짜:")
        date_row.addWidget(self.lbl_date_from)
        date_row.addWidget(self.date_from)
        date_row.addSpacing(18)
        date_row.addWidget(self.lbl_date_to)
        date_row.addWidget(self.date_to)
        date_row.addStretch(1)
        layout.addLayout(date_row)

        mode_help = QLabel(
            "지정 변경: 첫 날짜의 모든 관련 데이터를 두 번째 날짜로 이동합니다.\n"
            "다중 자동보정: 선택 범위의 매출을 OS_MASTER.SAL_DT의 실제 날짜로 옮깁니다.\n"
            "SAL_DT까지 틀어진 매출은 지정 변경 + 강제변경으로 옮기세요."
        )
        mode_help.setWordWrap(True)
        mode_help.setStyleSheet("font-size:11px; color:#7f8c8d;")
        layout.addWidget(mode_help)

        self.chk_force_sales_date = QCheckBox("강제변경 (충돌 시 옮겨오는 매출의 SEQ 재번호)")
        self.chk_force_sales_date.setToolTip("지정 변경·다중 자동보정 모두 사용 가능. 첫 충돌은 100 접두, 연쇄 충돌은 1001·1002 등으로 구분해 관련 테이블을 함께 변경합니다.")
        layout.addWidget(self.chk_force_sales_date)

        self.radio_single_date.toggled.connect(self.update_date_mode_labels)
        self.update_date_mode_labels()
        btn = QPushButton("매출일자 변경 실행")
        btn.setFixedSize(210, 42)
        btn.setStyleSheet(self.primary_button_style(True))
        btn.clicked.connect(self.run_sales_date_change)
        layout.addWidget(btn, alignment=Qt.AlignRight)
        layout.addStretch(1)
        return page

    def update_date_mode_labels(self):
        if self.radio_single_date.isChecked():
            self.lbl_date_from.setText("기존 날짜:")
            self.lbl_date_to.setText("변경 날짜:")
        else:
            self.lbl_date_from.setText("조회 시작일:")
            self.lbl_date_to.setText("조회 종료일:")
        self.chk_force_sales_date.setEnabled(True)

    def on_show(self):
        self.show_feature(self.current_feature_key, load_data=True)

    def log_msg(self, message, error=False):
        color = "#c0392b" if error else "#2c3e50"
        now = datetime.datetime.now().strftime("%H:%M:%S")
        self.log.append(f'<span style="color:{color};">[{now}] {message}</span>')
        self.log.verticalScrollBar().setValue(self.log.verticalScrollBar().maximum())
        write_debug(f"[AdminTools] {message}", force=error)
        QApplication.processEvents()

    def decode_db_text(self, value):
        text = manual_decode(value)
        try:
            return str(text).encode('cp1252').decode('cp949', errors='replace').strip()
        except:
            return str(text).strip()

    def relation_exists(self, cur, table_name):
        cur.execute(
            "SELECT COUNT(*) FROM RDB$RELATIONS WHERE RDB$RELATION_NAME = ?",
            (table_name.upper(),)
        )
        row = cur.fetchone()
        return bool(row and int(row[0]) > 0)

    def field_exists(self, cur, table_name, field_name):
        cur.execute(
            "SELECT COUNT(*) FROM RDB$RELATION_FIELDS "
            "WHERE RDB$RELATION_NAME = ? AND RDB$FIELD_NAME = ?",
            (table_name.upper(), field_name.upper())
        )
        row = cur.fetchone()
        return bool(row and int(row[0]) > 0)

    def execute_transaction(self, action_name, callback):
        if self._transaction_running:
            return False, None
        self._transaction_running = True
        try:
            con, cur = get_safe_db_connection()
        except Exception:
            self._transaction_running = False
            raise
        if not con:
            self._transaction_running = False
            self.log_msg(f"{action_name}: {get_db_connection_failure_message()}", True)
            QMessageBox.critical(self, "오류", get_db_connection_failure_message())
            return False, None

        result = None
        try:
            result = callback(cur)
            con.commit()
            self.log_msg(f"{action_name}: 완료")
            return True, result
        except Exception as e:
            try:
                con.rollback()
            except:
                pass
            msg = safe_err_msg(e)
            self.log_msg(f"{action_name}: 실패 - {msg}", True)
            write_debug(f"[AdminTools] {action_name} error: {msg}", force=True)
            QMessageBox.critical(self, "오류", f"{action_name} 중 오류가 발생했습니다.\n전체 작업을 취소했습니다.\n\n{msg}")
            return False, None
        finally:
            try:
                con.close()
            except:
                pass
            self._transaction_running = False

    def _set_payment_mode_state(self, mode, detail=""):
        """선택 POS의 현재 선·후불 상태를 라디오 버튼과 안내문에 반영합니다."""
        radios = (self.radio_prepaid, self.radio_postpaid, self.radio_abnormal)
        for radio in radios:
            radio.setAutoExclusive(False)
            radio.setChecked(False)
        for radio in radios:
            radio.setAutoExclusive(True)

        if mode == "prepaid":
            self.radio_prepaid.setChecked(True)
            text = "현재 설정: 선불제"
            style = "background:#eafaf1; color:#1e8449; border:1px solid #a9dfbf;"
        elif mode == "postpaid":
            self.radio_postpaid.setChecked(True)
            text = "현재 설정: 후불제"
            style = "background:#ebf5fb; color:#21618c; border:1px solid #aed6f1;"
        elif mode == "loading":
            text = "현재 설정: 조회 중..."
            style = "background:#f4f6f7; color:#566573; border:1px solid #d5d8dc;"
        else:
            self.radio_abnormal.setChecked(True)
            text = "현재 설정: 비정상"
            style = "background:#fdedec; color:#922b21; border:1px solid #f5b7b1;"

        if detail:
            text += "\n" + detail
        self.mode_status_label.setText(text)
        self.mode_status_label.setStyleSheet(
            style + " border-radius:5px; padding:5px; font-size:11px; font-weight:bold;"
        )

    def load_pos_list(self):
        selected_pos = None
        current = self.pos_list.currentItem()
        if current:
            selected_pos = current.data(Qt.UserRole)

        target_row = -1
        loaded_count = 0
        load_ok = False
        con, cur = get_safe_db_connection()
        if not con:
            self.pos_list.clear()
            self.log_msg("POS 목록 조회: " + get_db_connection_failure_message(), True)
            self._set_payment_mode_state("abnormal", "DB 연결에 실패했습니다.")
            return
        try:
            cur.execute("SELECT POS_NO FROM SS_MASTER ORDER BY POS_NO")
            rows = cur.fetchall()
            loaded_count = len(rows)
            self.pos_list.blockSignals(True)
            self.pos_list.clear()
            for row_index, row in enumerate(rows):
                pos_no = manual_decode(row[0]).strip()
                item = QListWidgetItem(pos_no)
                item.setData(Qt.UserRole, pos_no)
                self.pos_list.addItem(item)
                if selected_pos and pos_no == selected_pos:
                    target_row = row_index
            if self.pos_list.count() > 0:
                self.pos_list.setCurrentRow(target_row if target_row >= 0 else 0)
            self.pos_list.blockSignals(False)
            load_ok = True
            self.log_msg(f"POS 목록 {loaded_count}건을 불러왔습니다.")
        except Exception as e:
            self.pos_list.blockSignals(False)
            self.log_msg(f"POS 목록 조회 실패: {safe_err_msg(e)}", True)
            self._set_payment_mode_state("abnormal", "현재 설정을 조회하지 못했습니다.")
        finally:
            try:
                con.close()
            except:
                pass

        # 목록 조회 연결을 먼저 닫은 뒤 현재 상태를 별도 조회하여 attachment 중첩을 피합니다.
        if load_ok:
            if self.pos_list.count() > 0:
                self.load_selected_pos_mode(self.pos_list.currentItem(), None)
            else:
                self._set_payment_mode_state("abnormal", "등록된 POS가 없습니다.")

    def load_selected_pos_mode(self, current=None, previous=None):
        """선택한 POS의 OP_IDX 001/002 값을 읽어 현재 선·후불 상태를 표시합니다."""
        item = current if current is not None else self.pos_list.currentItem()
        pos_no = item.data(Qt.UserRole) if item else None
        if not pos_no:
            self._set_payment_mode_state("abnormal", "POS를 선택하세요.")
            return

        self._set_payment_mode_state("loading")
        con, cur = get_safe_db_connection()
        if not con:
            self.log_msg("선후불 현재값 조회: " + get_db_connection_failure_message(), True)
            self._set_payment_mode_state("abnormal", "DB 연결에 실패했습니다.")
            return

        try:
            cur.execute(
                "SELECT OP_IDX, OP_SET_YN FROM SS_OPTION_POS "
                "WHERE OP_POS_NO = ? AND OP_IDX IN ('001', '002') ORDER BY OP_IDX",
                (pos_no,)
            )
            values = {"001": [], "002": []}
            for op_idx_raw, set_yn_raw in cur.fetchall():
                op_idx = manual_decode(op_idx_raw).strip()
                set_yn = manual_decode(set_yn_raw).strip().upper()
                if op_idx in values:
                    values[op_idx].append(set_yn)

            prepaid_values = values["001"]
            postpaid_values = values["002"]
            prepaid_normal = len(prepaid_values) == 1 and prepaid_values[0] == "Y"
            prepaid_off = len(prepaid_values) == 1 and prepaid_values[0] == "N"
            postpaid_normal = len(postpaid_values) == 1 and postpaid_values[0] == "Y"
            postpaid_off = len(postpaid_values) == 1 and postpaid_values[0] == "N"

            if prepaid_normal and postpaid_off:
                self._set_payment_mode_state("prepaid")
            elif prepaid_off and postpaid_normal:
                self._set_payment_mode_state("postpaid")
            else:
                detail = "001/002 옵션 누락·중복 또는 값 조합 오류"
                self._set_payment_mode_state("abnormal", detail)
            self.log_msg(f"POS {pos_no} 선후불 현재값을 조회했습니다.")
        except Exception as e:
            self.log_msg(f"POS {pos_no} 선후불 현재값 조회 실패: {safe_err_msg(e)}", True)
            self._set_payment_mode_state("abnormal", "현재 설정을 조회하지 못했습니다.")
        finally:
            try:
                con.close()
            except:
                pass

    def apply_payment_mode(self):
        selected_item = self.pos_list.currentItem()
        pos_no = selected_item.data(Qt.UserRole) if selected_item else None
        if not pos_no:
            QMessageBox.warning(self, "알림", "변경할 POS 번호를 선택하세요.")
            return
        prepaid_checked = self.radio_prepaid.isChecked()
        postpaid_checked = self.radio_postpaid.isChecked()
        if not prepaid_checked and not postpaid_checked:
            QMessageBox.warning(
                self,
                "알림",
                "현재 설정이 비정상입니다. 변경할 선불제 또는 후불제를 직접 선택하세요."
            )
            return
        prepaid = prepaid_checked
        mode_name = "선불제" if prepaid else "후불제"
        reply = QMessageBox.question(
            self,
            "선후불 변경 확인",
            f"POS {pos_no}의 주문방식을 [{mode_name}]로 변경하시겠습니까?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return

        def action(cur):
            # 행 누락/중복 상태에서 UPDATE만 실행하면 성공처럼 보이지만 비정상 상태가 남을 수 있습니다.
            # 정확히 001/002 각 1건이 있을 때만 값을 변경하고, 아니면 전체 롤백합니다.
            row_counts = {}
            for op_idx in ("001", "002"):
                cur.execute(
                    "SELECT COUNT(*) FROM SS_OPTION_POS WHERE OP_POS_NO = ? AND OP_IDX = ?",
                    (pos_no, op_idx)
                )
                row = cur.fetchone()
                row_counts[op_idx] = int(row[0]) if row else 0
            if row_counts.get("001") != 1 or row_counts.get("002") != 1:
                raise Exception(
                    "선후불 옵션 001/002가 누락 또는 중복되어 변경할 수 없습니다. "
                    "옵션누락 복구 후 다시 확인하세요."
                )

            expected_001 = 'Y' if prepaid else 'N'
            expected_002 = 'N' if prepaid else 'Y'
            cur.execute(
                "UPDATE SS_OPTION_POS SET OP_SET_YN = ?, SEND_YN = 'N' "
                "WHERE OP_POS_NO = ? AND OP_IDX = '001'",
                (expected_001, pos_no)
            )
            cur.execute(
                "UPDATE SS_OPTION_POS SET OP_SET_YN = ?, SEND_YN = 'N' "
                "WHERE OP_POS_NO = ? AND OP_IDX = '002'",
                (expected_002, pos_no)
            )

            cur.execute(
                "SELECT OP_IDX, OP_SET_YN FROM SS_OPTION_POS "
                "WHERE OP_POS_NO = ? AND OP_IDX IN ('001', '002') ORDER BY OP_IDX",
                (pos_no,)
            )
            verify = {}
            for op_idx_raw, set_yn_raw in cur.fetchall():
                op_idx = manual_decode(op_idx_raw).strip()
                set_yn = manual_decode(set_yn_raw).strip().upper()
                verify.setdefault(op_idx, []).append(set_yn)
            if verify.get("001") != [expected_001] or verify.get("002") != [expected_002]:
                raise Exception("변경 후 선후불 옵션 검증에 실패했습니다.")
            return mode_name

        ok, _ = self.execute_transaction("선후불 변경", action)
        if ok:
            QMessageBox.information(self, "완료", f"POS {pos_no}를 {mode_name}로 변경했습니다.")
            self.load_selected_pos_mode(self.pos_list.currentItem(), None)

    def load_group_tables(self):
        # DB 접속/조회 실패 시 이전 검색 결과를 잘못 사용하지 않도록 먼저 비웁니다.
        self.group_table_list.clear()
        con, cur = get_safe_db_connection()
        if not con:
            self.log_msg("그룹 테이블 검색: " + get_db_connection_failure_message(), True)
            return
        try:
            cur.execute(
                "SELECT TBL_NO, TBL_NM FROM TI_MASTER "
                "WHERE ((GRP_NO <> '') OR (GRP_MST_YN <> '') OR (GRP_SET_SW = 1)) "
                "ORDER BY GRP_NO, GRP_MST_YN, TBL_NM"
            )
            rows = cur.fetchall()
            self.group_table_list.clear()
            for tbl_no_raw, tbl_nm_raw in rows:
                tbl_no = manual_decode(tbl_no_raw).strip()
                tbl_nm = self.decode_db_text(tbl_nm_raw)
                item = QListWidgetItem(f"{tbl_no}  |  {tbl_nm}")
                item.setData(Qt.UserRole, tbl_no)
                self.group_table_list.addItem(item)
            self.log_msg(f"그룹 설정이 남은 테이블 {len(rows)}건을 찾았습니다.")
        except Exception as e:
            self.log_msg(f"그룹 테이블 검색 실패: {safe_err_msg(e)}", True)
        finally:
            try:
                con.close()
            except:
                pass

    def force_group_cancel(self):
        item = self.group_table_list.currentItem()
        if not item:
            QMessageBox.warning(self, "알림", "강제 취소할 테이블을 선택하세요.")
            return
        tbl_no = item.data(Qt.UserRole)
        reply = QMessageBox.warning(
            self,
            "강제그룹취소 확인",
            f"선택한 테이블 [{tbl_no}]이 속한 그룹정보와 테이블 락을 해제합니다.\n\n계속 진행하시겠습니까?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return

        def action(cur):
            cur.execute("SELECT GRP_NO FROM TI_MASTER WHERE TBL_NO = ?", (tbl_no,))
            row = cur.fetchone()
            group_no = manual_decode(row[0]).strip() if row and row[0] is not None else ""
            target_tables = []
            if group_no:
                cur.execute("SELECT TBL_NO FROM TI_MASTER WHERE GRP_NO = ?", (group_no,))
                target_tables = [manual_decode(r[0]).strip() for r in cur.fetchall()]
            if tbl_no not in target_tables:
                target_tables.append(tbl_no)

            # 기존 관리자 도구는 그룹 해제 사실을 각 POS의 OS_TABLE_CHANGE에 ORDER_SW='1'로 기록합니다.
            change_insert_count = 0
            current_sal_ymd = ""
            if self.relation_exists(cur, "OC_REGISTER"):
                cur.execute(
                    "SELECT CASE WHEN MAX(SAL_YMD) IS NULL THEN '' ELSE MAX(SAL_YMD) END "
                    "FROM OC_REGISTER WHERE OC_GB = '1'"
                )
                date_row = cur.fetchone()
                current_sal_ymd = manual_decode(date_row[0]).strip() if date_row else ""

            pos_numbers = []
            if self.relation_exists(cur, "SS_MASTER"):
                cur.execute("SELECT POS_NO FROM SS_MASTER ORDER BY POS_NO")
                pos_numbers = [manual_decode(r[0]).strip() for r in cur.fetchall()]

            can_write_change = (
                bool(current_sal_ymd) and bool(pos_numbers) and
                self.relation_exists(cur, "OS_TABLE_CHANGE")
            )

            for target in target_tables:
                if can_write_change:
                    for pos_no in pos_numbers:
                        cur.execute(
                            "SELECT COUNT(*) FROM OS_TABLE_CHANGE "
                            "WHERE SAL_YMD = ? AND TBL_NO = ? AND POS_NO = ? AND ORDER_SW = ?",
                            (current_sal_ymd, target, pos_no, '1')
                        )
                        exists_row = cur.fetchone()
                        exists_count = int(exists_row[0]) if exists_row else 0
                        if exists_count == 0:
                            cur.execute(
                                "INSERT INTO OS_TABLE_CHANGE "
                                "(SAL_YMD, TBL_NO, POS_NO, ORDER_SW) VALUES (?, ?, ?, ?)",
                                (current_sal_ymd, target, pos_no, '1')
                            )
                            change_insert_count += 1

                cur.execute(
                    "UPDATE TI_MASTER SET GRP_SET_SW = '0', GRP_NO = '', GRP_MST_YN = '' "
                    "WHERE TBL_NO = ?",
                    (target,)
                )
                cur.execute(
                    "UPDATE OS_TABLE_LOCK SET LOCK_SW = '0', POS_NO = '' WHERE TBL_NO = ?",
                    (target,)
                )
            return len(target_tables), change_insert_count

        ok, result = self.execute_transaction("강제그룹취소", action)
        if ok:
            count, change_count = result
            QMessageBox.information(
                self,
                "완료",
                f"그룹 테이블 {count}건의 설정과 락을 해제했습니다.\n"
                f"POS 변경 알림 {change_count}건을 생성했습니다."
            )
            self.load_group_tables()

    def unlock_all_tables(self):
        reply = QMessageBox.question(
            self,
            "테이블 락 제거 확인",
            "OS_TABLE_LOCK에 남은 전체 테이블 락을 해제하시겠습니까?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return

        def action(cur):
            if not self.relation_exists(cur, "OS_TABLE_LOCK"):
                raise Exception("OS_TABLE_LOCK 테이블이 없습니다.")
            cur.execute("DELETE FROM OS_TABLE_LOCK WHERE TBL_NO = '9999'")
            cur.execute("UPDATE OS_TABLE_LOCK SET LOCK_SW = '0', POS_NO = '' WHERE LOCK_SW <> '0'")
            return True

        ok, _ = self.execute_transaction("전체 테이블 락 제거", action)
        if ok:
            QMessageBox.information(self, "완료", "전체 테이블 락을 해제했습니다.")

    def cleanup_kiosk_keymap(self):
        reply = QMessageBox.warning(
            self,
            "키오스크 키맵 정리 확인",
            "잘못 연결되거나 중복된 키오스크 키맵 데이터를 정리합니다.\n\n계속 진행하시겠습니까?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return

        def action(cur):
            required = ["PI_KIOSK_C_SET", "PI_SETITEM", "PI_SETGROUP"]
            for table in required:
                if not self.relation_exists(cur, table):
                    raise Exception(f"필수 테이블이 없습니다: {table}")

            cur.execute(
                "DELETE FROM PI_KIOSK_C_SET A "
                "WHERE A.KIOSK_SET_TYPE = 10 AND A.PROD_CD IS NOT NULL "
                "AND NOT EXISTS ("
                " SELECT 1 FROM PI_SETITEM B JOIN PI_SETGROUP C "
                " ON C.SETGRP_PROD_NO = B.SETITEM_PROD_NO "
                " WHERE B.SETITEM_PROD_NO = A.SETGRP_PROD_NO "
                " AND C.PROD_G_CD = A.PROD_G_CD "
                " AND B.PROD_I_CD = A.PROD_CD)"
            )
            removed_invalid_10 = cur.rowcount
            cur.execute(
                "DELETE FROM PI_KIOSK_C_SET A "
                "WHERE A.KIOSK_SET_TYPE = 11 AND A.PROD_CD IS NOT NULL "
                "AND NOT EXISTS ("
                " SELECT 1 FROM PI_SETITEM B JOIN PI_SETGROUP C "
                " ON C.SETGRP_PROD_NO = B.SETITEM_PROD_NO "
                " WHERE B.SETITEM_PROD_NO = A.SETGRP_PROD_NO "
                " AND C.PROD_G_CD = A.PROD_G_CD "
                " AND B.PROD_I_CD = A.PROD_CD)"
            )
            removed_invalid_11 = cur.rowcount

            cur.execute(
                "SELECT PROD_CD, COUNT(*) FROM PI_KIOSK_C_SET "
                "WHERE KIOSK_SET_TYPE = 1 AND PROD_CD IS NOT NULL "
                "GROUP BY PROD_CD HAVING COUNT(*) > 1"
            )
            duplicate_groups = cur.fetchall()
            duplicate_deleted = 0

            for prod_cd, count_value in duplicate_groups:
                remaining = int(count_value)
                while remaining > 1:
                    cur.execute(
                        "SELECT FIRST 1 RDB$DB_KEY FROM PI_KIOSK_C_SET "
                        "WHERE KIOSK_SET_TYPE = 1 AND PROD_CD = ? AND IMAGE_DATA IS NULL "
                        "ORDER BY PAGE_NO",
                        (prod_cd,)
                    )
                    target_row = cur.fetchone()
                    if not target_row:
                        cur.execute(
                            "SELECT FIRST 1 RDB$DB_KEY FROM PI_KIOSK_C_SET "
                            "WHERE KIOSK_SET_TYPE = 1 AND PROD_CD = ? ORDER BY PAGE_NO",
                            (prod_cd,)
                        )
                        target_row = cur.fetchone()
                    if not target_row:
                        raise Exception(f"중복 키맵 삭제 대상을 찾지 못했습니다: {manual_decode(prod_cd)}")
                    cur.execute(
                        "DELETE FROM PI_KIOSK_C_SET WHERE RDB$DB_KEY = ?",
                        (target_row[0],)
                    )
                    duplicate_deleted += 1
                    remaining -= 1

            cur.execute(
                "SELECT PROD_CD FROM PI_KIOSK_C_SET "
                "WHERE KIOSK_SET_TYPE = 1 AND PROD_CD IS NOT NULL "
                "GROUP BY PROD_CD HAVING COUNT(*) > 1"
            )
            verify_rows = cur.fetchall()
            if verify_rows:
                raise Exception("중복 키맵이 완전히 제거되지 않아 작업을 취소했습니다.")

            return removed_invalid_10, removed_invalid_11, duplicate_deleted

        ok, result = self.execute_transaction("키오스크 키맵 정리", action)
        if ok:
            invalid10, invalid11, duplicated = result
            message = (
                "키오스크 키맵 정리가 완료되었습니다.\n\n"
                f"TYPE 10 잘못된 연결: {invalid10 if invalid10 != -1 else '처리됨'}\n"
                f"TYPE 11 잘못된 연결: {invalid11 if invalid11 != -1 else '처리됨'}\n"
                f"중복 삭제: {duplicated}건"
            )
            QMessageBox.information(self, "완료", message)

    def _date_values(self):
        old_or_start = self.date_from.date().toString("yyyyMMdd")
        new_or_end = self.date_to.date().toString("yyyyMMdd")
        new_iso = self.date_to.date().toString("yyyy-MM-dd")
        return old_or_start, new_or_end, new_iso

    def run_sales_date_change(self):
        if self.radio_single_date.isChecked():
            self.run_single_date_change()
        else:
            self.run_multi_date_fix()

    def run_single_date_change(self):
        old_ymd, new_ymd, new_iso = self._date_values()
        if old_ymd == new_ymd:
            QMessageBox.warning(self, "알림", "기존 날짜와 변경 날짜가 같습니다.")
            return
        forced = self.chk_force_sales_date.isChecked()
        force_note = ("\n강제변경: 변경 날짜에 매출이 있어도 옮겨오는 매출의 SEQ에 100 접두를 적용해 합칩니다.\n"
                      "SAL_DT 날짜도 변경 날짜로 함께 맞춥니다. 마감 집계는 재계산하지 않습니다.\n") if forced else ""
        reply = QMessageBox.warning(
            self,
            "매출일자 변경 확인",
            f"[{old_ymd}] 매출 데이터를 [{new_ymd}]로 변경합니다.\n"
            f"{force_note}"
            "관련 테이블이 한 트랜잭션으로 처리됩니다.\n\n계속 진행하시겠습니까?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return

        def action(cur):
            if not self.relation_exists(cur, "OS_MASTER"):
                raise Exception("OS_MASTER 테이블이 없습니다.")
            cur.execute("SELECT COUNT(*) FROM OS_MASTER WHERE SAL_YMD = ?", (old_ymd,))
            source_row = cur.fetchone()
            source_count = int(source_row[0]) if source_row else 0
            if source_count <= 0:
                raise Exception(f"기존 날짜 [{old_ymd}]에 변경할 매출이 없습니다.")
            cur.execute("SELECT COUNT(*) FROM OS_MASTER WHERE SAL_YMD = ?", (new_ymd,))
            row = cur.fetchone()
            target_count = int(row[0]) if row else 0
            if target_count > 0 and not forced:
                raise Exception(
                    f"변경할 날짜 [{new_ymd}]에 이미 매출이 존재합니다.\n"
                    "강제변경을 체크하면 SEQ를 재번호해 합칠 수 있습니다."
                )
            forced_days, forced_rows = (0, 0)
            extra_tables = []
            if forced:
                extra_tables = self._extra_sales_tables(cur)
                forced_days, forced_rows = self._force_single_date_sequences(
                    cur, old_ymd, new_ymd, extra_tables)

            if self.field_exists(cur, "OS_MASTER", "SAL_DT"):
                # SAL_DT까지 틀어진 매출을 지정 날짜로 옮긴 뒤, 다중 자동보정이
                # 원래 날짜로 되돌리지 않도록 SAL_DT 날짜 부분도 함께 맞춥니다.
                cur.execute(
                    "UPDATE OS_MASTER SET SAL_DT = CAST(? AS VARCHAR(10)) || SUBSTRING(SAL_DT FROM 11 FOR 9) "
                    "WHERE SAL_YMD = ? AND SAL_DT IS NOT NULL AND CHAR_LENGTH(SAL_DT) >= 10",
                    (new_iso, old_ymd),
                )
            processed = []
            # OS_MASTER를 마지막에 변경해야 연결 테이블 보정과 검증이 안전합니다.
            table_plan = list(self.DATE_TABLES_WITH_TIMESTAMP)
            table_plan.append(("OS_MASTER", "UPD_DT"))
            for table, timestamp_col in table_plan:
                if not self.relation_exists(cur, table):
                    continue
                if not self.field_exists(cur, table, "SAL_YMD"):
                    continue
                if self.field_exists(cur, table, timestamp_col):
                    sql = (
                        f"UPDATE {table} SET SAL_YMD = ?, "
                        f"{timestamp_col} = CAST(? AS VARCHAR(10)) || SUBSTRING({timestamp_col} FROM 11 FOR 9) "
                        "WHERE SAL_YMD = ?"
                    )
                    cur.execute(sql, (new_ymd, new_iso, old_ymd))
                else:
                    cur.execute(f"UPDATE {table} SET SAL_YMD = ? WHERE SAL_YMD = ?", (new_ymd, old_ymd))
                processed.append(table)

            for table in self.DATE_TABLES_WITHOUT_TIMESTAMP:
                if self.relation_exists(cur, table) and self.field_exists(cur, table, "SAL_YMD"):
                    cur.execute(f"UPDATE {table} SET SAL_YMD = ? WHERE SAL_YMD = ?", (new_ymd, old_ymd))
                    processed.append(table)

            for table in extra_tables:
                if table in processed:
                    continue
                cur.execute(f"UPDATE {table} SET SAL_YMD = ? WHERE SAL_YMD = ?", (new_ymd, old_ymd))
                processed.append(table)

            skipped_closing = []
            for closing_table in ("OC_REGISTER", "OC_DAY_PASSMONEY"):
                if not self.relation_exists(cur, closing_table) or not self.field_exists(cur, closing_table, "SAL_YMD"):
                    continue
                cur.execute(f"SELECT COUNT(*) FROM {closing_table} WHERE SAL_YMD = ?", (new_ymd,))
                closing_row = cur.fetchone()
                if forced and closing_row and int(closing_row[0]) > 0:
                    # 마감 집계는 기존 날짜 행과 합산하지 않고 그대로 둡니다.
                    skipped_closing.append(closing_table)
                    continue
                cur.execute(f"UPDATE {closing_table} SET SAL_YMD = ? WHERE SAL_YMD = ?", (new_ymd, old_ymd))
                processed.append(closing_table)

            cur.execute("SELECT COUNT(*) FROM OS_MASTER WHERE SAL_YMD = ?", (old_ymd,))
            remain_row = cur.fetchone()
            if remain_row and int(remain_row[0]) > 0:
                raise Exception("OS_MASTER 기존 날짜 데이터가 남아 있어 작업을 취소했습니다.")
            return source_count, processed, forced_days, forced_rows, skipped_closing

        ok, result = self.execute_transaction("지정 매출일자 변경", action)
        if ok:
            count, tables, forced_days, forced_rows, skipped_closing = result
            self.log_msg(f"처리 테이블: {', '.join(tables)}")
            if forced_days:
                self.log_msg(f"강제변경: 원본 날짜 {forced_days}일, 번호 필드 변경 {forced_rows}건")
            if skipped_closing:
                self.log_msg(f"마감 집계는 기존 날짜 행과 합치지 않고 그대로 뒀습니다: {', '.join(skipped_closing)}")
            QMessageBox.information(
                self,
                "완료",
                f"매출일자 변경이 완료되었습니다.\n{old_ymd} → {new_ymd}\nOS_MASTER 기준 {count}건"
                + (f"\n강제변경: 번호 필드 변경 {forced_rows}건" if forced_days else "")
                + ("\n마감 집계는 재계산하지 않았습니다. 마감 보고서를 확인하세요." if forced else "")
            )

    def _check_unhandled_sales_tables(self, cur, start_ymd, end_ymd):
        """Abort when a linked sale row lives in a table we do not move."""
        planned_tables = {"OS_MASTER"}
        planned_tables.update(name for name, _ in self.DATE_TABLES_WITH_TIMESTAMP)
        planned_tables.update(self.DATE_TABLES_WITHOUT_TIMESTAMP)
        planned_tables.update(self.MULTI_DATE_CHILD_TABLES)
        cur.execute(
            "SELECT TRIM(RDB$RELATION_NAME) FROM RDB$RELATION_FIELDS "
            "WHERE RDB$FIELD_NAME IN ('SAL_YMD', 'SAL_SEQ') "
            "GROUP BY RDB$RELATION_NAME HAVING COUNT(*) = 2"
        )
        unhandled = []
        for (table,) in cur.fetchall():
            if table in planned_tables or not table.startswith(("OS_", "CS_", "MS_")):
                continue
            cur.execute(
                f"SELECT FIRST 1 1 FROM {table} A WHERE A.SAL_YMD BETWEEN ? AND ? "
                "AND EXISTS (SELECT 1 FROM OS_MASTER M WHERE M.SAL_YMD = A.SAL_YMD "
                "AND M.SAL_SEQ = A.SAL_SEQ)",
                (start_ymd, end_ymd)
            )
            if cur.fetchone():
                unhandled.append(table)
        if unhandled:
            raise Exception(
                "관련 매출 행이 있는 미지원 테이블을 발견해 작업을 취소했습니다: "
                + ", ".join(sorted(unhandled))
            )

    def _extra_sales_tables(self, cur):
        """Linked OS/CS/MS tables with SAL_YMD+SAL_SEQ outside the planned list."""
        planned_tables = {"OS_MASTER"}
        planned_tables.update(name for name, _ in self.DATE_TABLES_WITH_TIMESTAMP)
        planned_tables.update(self.DATE_TABLES_WITHOUT_TIMESTAMP)
        planned_tables.update(self.MULTI_DATE_CHILD_TABLES)
        cur.execute(
            "SELECT TRIM(RDB$RELATION_NAME) FROM RDB$RELATION_FIELDS "
            "WHERE RDB$FIELD_NAME IN ('SAL_YMD', 'SAL_SEQ') "
            "GROUP BY RDB$RELATION_NAME HAVING COUNT(*) = 2"
        )
        return sorted(
            table for (table,) in cur.fetchall()
            if table not in planned_tables and table.startswith(("OS_", "CS_", "MS_"))
        )

    def _force_single_date_sequences(self, cur, old_ymd, new_ymd, extra_tables=()):
        """Renumber incoming SEQ values for a designated-date move."""
        cur.execute("SELECT SAL_YMD, SAL_SEQ FROM OS_MASTER WHERE SAL_YMD = ?", (old_ymd,))
        source_rows = [(str(day).strip(), seq) for day, seq in cur.fetchall()]
        if not source_rows:
            return 0, 0
        master_targets = {(day, str(seq).strip()): new_ymd for day, seq in source_rows}
        return self._force_sequences(cur, source_rows, master_targets, extra_tables)

    def _force_multi_date_sequences(self, cur, start_ymd, end_ymd):
        """Move incoming sale sequences before dates change, in the same transaction."""
        cur.execute(
            "SELECT SAL_YMD, SAL_SEQ, SAL_DT FROM OS_MASTER "
            "WHERE SAL_YMD BETWEEN ? AND ?", (start_ymd, end_ymd)
        )
        rows = cur.fetchall()
        if not rows:
            return 0, 0

        def target_date(stamp, original):
            value = str(stamp or "")[:10].replace("-", "")
            return value if len(value) == 8 and value.isdigit() else original

        source_rows = [(str(day).strip(), seq) for day, seq, _ in rows]
        master_targets = {
            (str(day).strip(), str(seq).strip()): target_date(stamp, str(day).strip())
            for day, seq, stamp in rows
        }
        return self._force_sequences(cur, source_rows, master_targets)

    def _force_sequences(self, cur, source_rows, master_targets, extra_tables=()):
        """Prefix incoming SEQ values with 100 when the target day collides.

        source_rows: [(SAL_YMD, SAL_SEQ)] rows that will move.
        master_targets: {(SAL_YMD, str(SAL_SEQ)): target SAL_YMD}
        """
        if not source_rows:
            return 0, 0
        for day, seq in source_rows:
            if seq is None or not str(seq).strip().isdigit():
                raise Exception(f"강제변경은 숫자형 SAL_SEQ만 처리할 수 있습니다: {day}/{seq}")

        def seq_key(value):
            # '001' and '1' are the same numeric key in Firebird comparisons.
            text_value = str(value).strip()
            return str(int(text_value)) if text_value.isdigit() else text_value

        source_days = sorted({day for day, _ in source_rows})
        history_rows = []
        if self.relation_exists(cur, "OS_ORDER_H"):
            placeholders = ", ".join("?" for _ in source_days)
            cur.execute(
                "SELECT SAL_YMD, SEQ, POS_NO, SAL_SEQ, UPD_DT FROM OS_ORDER_H "
                f"WHERE SAL_YMD IN ({placeholders})", tuple(source_days)
            )
            history_rows = [(str(day).strip(), seq, pos, sal_seq, stamp)
                            for day, seq, pos, sal_seq, stamp in cur.fetchall()]
        destination_days = {master_targets.get((day, str(seq).strip()), day)
                            for day, seq in source_rows}
        destination_days.update(
            master_targets.get((day, str(sal_seq).strip()), day)
            for day, _, _, sal_seq, _ in history_rows
        )
        # Existing rows on every destination day count as collisions, even
        # when that day lies inside the selected range. Only the moving
        # rows themselves are excluded.
        source_keys = {(day, seq_key(seq)) for day, seq in source_rows}
        history_keys = {(day, seq_key(seq), pos) for day, seq, pos, _, _ in history_rows}
        external_rows = []
        external_history = []
        for day in destination_days:
            cur.execute("SELECT SAL_SEQ FROM OS_MASTER WHERE SAL_YMD = ?", (day,))
            external_rows.extend(
                (day, str(seq).strip()) for (seq,) in cur.fetchall()
                if (day, seq_key(seq)) not in source_keys
            )
            if history_rows:
                cur.execute("SELECT SEQ, POS_NO FROM OS_ORDER_H WHERE SAL_YMD = ?", (day,))
                external_history.extend(
                    (day, str(seq).strip(), pos) for seq, pos in cur.fetchall()
                    if (day, seq_key(seq), pos) not in history_keys
                )

        # Reserve a distinct 100-prefixed namespace for each conflicting day.
        # The first uses "100" exactly; later collisions use "1001", "1002", ...
        # to stay within the 32-bit integer range used by MPOS.
        prefix_levels = {}

        def prefix_for(level):
            return "" if level < 0 else ("100" if level == 0 else "100" + str(level))

        for _ in range(100):
            projected = {}
            for day, seq in source_rows:
                key = ("master", master_targets.get((day, str(seq).strip()), day),
                       seq_key(prefix_for(prefix_levels.get(day, -1)) + str(seq).strip()))
                projected.setdefault(key, []).append(day)
            for day, seq in external_rows:
                projected.setdefault(("master", day, seq_key(seq)), []).append(None)
            for day, seq, pos, sal_seq, _ in history_rows:
                new_day = master_targets.get((day, str(sal_seq).strip()), day)
                key = ("history", new_day,
                       seq_key(prefix_for(prefix_levels.get(day, -1)) + str(seq).strip()), pos)
                projected.setdefault(key, []).append(day)
            for day, seq, pos in external_history:
                projected.setdefault(("history", day, seq_key(seq), pos), []).append(None)
            bump = set()
            for key, origins in projected.items():
                if len(origins) <= 1:
                    continue
                new_day = key[1]
                incoming = sorted({day for day in origins if day is not None and day != new_day})
                if not incoming:
                    raise Exception("기존 매출일자·SEQ에 중복이 있어 강제변경을 중단했습니다.")
                if len(origins) > len(incoming):
                    bump.update(incoming)
                else:
                    bump.update(incoming[1:])
            if not bump:
                break
            for day in bump:
                prefix_levels[day] = prefix_levels.get(day, -1) + 1
        else:
            raise Exception("100 접두 후보로도 매출 SEQ 충돌을 해결할 수 없습니다.")
        source_days = set(prefix_levels)
        if not source_days:
            return 0, 0

        tables = ["OS_MASTER"] + [name for name, _ in self.DATE_TABLES_WITH_TIMESTAMP]
        tables += self.DATE_TABLES_WITHOUT_TIMESTAMP
        tables += self.MULTI_DATE_CHILD_TABLES
        tables += list(extra_tables)
        tables = list(dict.fromkeys(tables))
        changes = 0
        for table in tables:
            if not self.relation_exists(cur, table):
                continue
            if not self.field_exists(cur, table, "SAL_YMD") or not self.field_exists(cur, table, "SAL_SEQ"):
                continue
            cur.execute(
                "SELECT f.RDB$FIELD_TYPE, f.RDB$FIELD_LENGTH FROM RDB$RELATION_FIELDS rf "
                "JOIN RDB$FIELDS f ON f.RDB$FIELD_NAME = rf.RDB$FIELD_SOURCE "
                "WHERE rf.RDB$RELATION_NAME = ? AND rf.RDB$FIELD_NAME = 'SAL_SEQ'",
                (table,)
            )
            field_type, field_length = cur.fetchone()
            max_numeric = {7: 32767, 8: 2147483647, 16: 9223372036854775807}
            for day in sorted(source_days):
                # Longer original values go first so 1 -> 1001 cannot occupy an old 1001 key.
                old_values = sorted(
                    {str(seq).strip() for old_day, seq in source_rows if old_day == day},
                    key=lambda value: (len(value), value), reverse=True
                )
                for old_seq in old_values:
                    if not old_seq.isdigit():
                        raise Exception("강제변경은 숫자형 SAL_SEQ만 처리할 수 있습니다.")
                    new_seq = prefix_for(prefix_levels[day]) + old_seq
                    if field_type in max_numeric and int(new_seq) > max_numeric[field_type]:
                        raise Exception(f"{table}.SAL_SEQ 숫자 범위를 초과합니다.")
                    if field_type in (14, 37) and len(new_seq) > field_length:
                        raise Exception(f"{table}.SAL_SEQ 길이를 초과합니다.")
                    cur.execute(
                        f"UPDATE {table} SET SAL_SEQ = ? WHERE SAL_YMD = ? AND SAL_SEQ = ?",
                        (new_seq, day, old_seq)
                    )
                    changes += max(cur.rowcount, 0)
                    if table == "OS_MASTER" and self.field_exists(cur, table, "SEQ"):
                        cur.execute(
                            "UPDATE OS_MASTER SET SEQ = ? "
                            "WHERE SAL_YMD = ? AND SEQ = ?",
                            (new_seq, day, old_seq)
                        )
                        changes += max(cur.rowcount, 0)
                    if table == "OS_ORDER_H" and self.field_exists(cur, table, "PRE_SAL_SEQ"):
                        cur.execute(
                            "UPDATE OS_ORDER_H SET PRE_SAL_SEQ = ? "
                            "WHERE SAL_YMD = ? AND PRE_SAL_SEQ = ?",
                            (new_seq, day, old_seq)
                        )
                        changes += max(cur.rowcount, 0)
            # OS_ORDER_H has a separate (SAL_YMD, SEQ, POS_NO) primary key.
            if table == "OS_ORDER_H" and self.field_exists(cur, table, "SEQ"):
                cur.execute(
                    "SELECT f.RDB$FIELD_TYPE, f.RDB$FIELD_LENGTH FROM RDB$RELATION_FIELDS rf "
                    "JOIN RDB$FIELDS f ON f.RDB$FIELD_NAME = rf.RDB$FIELD_SOURCE "
                    "WHERE rf.RDB$RELATION_NAME = 'OS_ORDER_H' AND rf.RDB$FIELD_NAME = 'SEQ'"
                )
                seq_type, seq_length = cur.fetchone()
                for day in sorted(source_days):
                    cur.execute("SELECT DISTINCT SEQ FROM OS_ORDER_H WHERE SAL_YMD = ?", (day,))
                    old_order_seqs = sorted(
                        (str(row[0]).strip() for row in cur.fetchall()),
                        key=lambda value: (len(value), value), reverse=True
                    )
                    for old_seq in old_order_seqs:
                        if not old_seq.isdigit():
                            raise Exception("OS_ORDER_H.SEQ는 숫자형이어야 합니다.")
                        new_seq = prefix_for(prefix_levels[day]) + old_seq
                        if seq_type in max_numeric and int(new_seq) > max_numeric[seq_type]:
                            raise Exception("OS_ORDER_H.SEQ 숫자 범위를 초과합니다.")
                        if seq_type in (14, 37) and len(new_seq) > seq_length:
                            raise Exception("OS_ORDER_H.SEQ 길이를 초과합니다.")
                        cur.execute(
                            "UPDATE OS_ORDER_H SET SEQ = ? WHERE SAL_YMD = ? AND SEQ = ?",
                            (new_seq, day, old_seq)
                        )
                        changes += max(cur.rowcount, 0)
                        if self.field_exists(cur, table, "PRE_SEQ"):
                            cur.execute(
                                "UPDATE OS_ORDER_H SET PRE_SEQ = ? "
                                "WHERE SAL_YMD = ? AND PRE_SEQ = ?",
                                (new_seq, day, old_seq)
                            )
                            changes += max(cur.rowcount, 0)
        return len(source_days), changes

    def run_multi_date_fix(self):
        start_ymd, end_ymd, _ = self._date_values()
        if start_ymd > end_ymd:
            QMessageBox.warning(self, "알림", "조회 시작일이 종료일보다 늦습니다.")
            return
        forced = self.chk_force_sales_date.isChecked()
        force_note = ("\n강제변경: 충돌하는 원본 날짜의 모든 매출 SEQ에 100 접두를 적용합니다.\n"
                      "연쇄 충돌은 1001·1002 접두로 구분합니다.\n"
                      "관련 테이블의 SEQ도 함께 변경합니다.\n") if forced else ""
        reply = QMessageBox.warning(
            self,
            "다중 날짜 보정 확인",
            f"[{start_ymd} ~ {end_ymd}] 범위의 매출을 SAL_DT 실제 날짜로 보정합니다.\n"
            f"{force_note}마감 집계(OC_REGISTER 등)의 금액은 날짜별로 재계산하지 않습니다.\n"
            "마감 보고서는 작업 후 별도로 검증하세요.\n"
            "POS 프로그램을 종료하고 DB 백업 후 진행하세요.\n\n계속 진행하시겠습니까?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return

        def action(cur):
            if not self.relation_exists(cur, "OS_MASTER"):
                raise Exception("OS_MASTER 테이블이 없습니다.")
            cur.execute("SELECT COUNT(*) FROM OS_MASTER WHERE SAL_YMD BETWEEN ? AND ?", (start_ymd, end_ymd))
            row = cur.fetchone()
            source_count = int(row[0]) if row else 0
            if source_count <= 0:
                raise Exception("선택한 범위에 보정할 매출이 없습니다.")

            cur.execute(
                "SELECT SAL_YMD, SAL_SEQ, SAL_DT FROM OS_MASTER "
                "WHERE SAL_YMD BETWEEN ? AND ?",
                (start_ymd, end_ymd)
            )
            needs_change = False
            for day, seq, stamp in cur.fetchall():
                try:
                    actual_day = datetime.datetime.strptime(
                        str(stamp or "").strip()[:10], "%Y-%m-%d"
                    ).strftime("%Y%m%d")
                except ValueError:
                    raise Exception(f"실제 매출시각 SAL_DT가 잘못되었습니다: {day}/{seq}")
                if actual_day != str(day).strip():
                    needs_change = True
            if not needs_change:
                return source_count, [], 0, 0

            self._check_unhandled_sales_tables(cur, start_ymd, end_ymd)

            forced_days, forced_rows = self._force_multi_date_sequences(cur, start_ymd, end_ymd) if forced else (0, 0)

            # 매출 한 건의 모든 관련 행은 OS_MASTER.SAL_DT를 기준으로 함께 이동합니다.
            # 먼저 원본 날짜별 임시 키 공간으로 전부 옮겨, 아직 이동하지 않은 행과
            # Firebird 기본키가 일시적으로 충돌하는 문제를 피합니다.
            cur.execute(
                "SELECT SAL_YMD, SAL_SEQ, SAL_DT FROM OS_MASTER "
                "WHERE SAL_YMD BETWEEN ? AND ? ORDER BY SAL_YMD, SAL_SEQ",
                (start_ymd, end_ymd)
            )
            moves = []
            source_days = set()
            for old_day, seq, stamp in cur.fetchall():
                stamp_text = str(stamp or "").strip()
                try:
                    actual_day = datetime.datetime.strptime(stamp_text[:10], "%Y-%m-%d").strftime("%Y%m%d")
                except ValueError:
                    raise Exception(f"실제 매출시각 SAL_DT가 잘못되었습니다: {old_day}/{seq}")
                moves.append((str(old_day).strip(), seq, actual_day))
                source_days.add(str(old_day).strip())
            projected = set()
            for old_day, seq, actual_day in moves:
                key = (actual_day, int(seq))
                if key in projected:
                    raise Exception(f"대상 매출일자·SEQ 중복: {actual_day}/{seq}. 강제변경을 확인하세요.")
                projected.add(key)
            for actual_day in {item[2] for item in moves} - source_days:
                cur.execute("SELECT SAL_SEQ FROM OS_MASTER WHERE SAL_YMD = ?", (actual_day,))
                for (seq,) in cur.fetchall():
                    if (actual_day, int(seq)) in projected:
                        raise Exception(f"기존 매출과 SEQ 충돌: {actual_day}/{seq}. 강제변경을 확인하세요.")

            temp_days = {}
            for index, day in enumerate(sorted(source_days), 1):
                candidate = f"8{index:07d}"
                cur.execute("SELECT COUNT(*) FROM OS_MASTER WHERE SAL_YMD = ?", (candidate,))
                if cur.fetchone()[0]:
                    raise Exception("임시 매출일자 공간이 이미 사용 중입니다.")
                temp_days[day] = candidate

            processed = []
            tables = [name for name, _ in self.DATE_TABLES_WITH_TIMESTAMP]
            tables += self.DATE_TABLES_WITHOUT_TIMESTAMP + self.MULTI_DATE_CHILD_TABLES + ["OS_MASTER"]
            mapped_tables = []
            for table in dict.fromkeys(tables):
                if not self.relation_exists(cur, table):
                    continue
                if not self.field_exists(cur, table, "SAL_YMD") or not self.field_exists(cur, table, "SAL_SEQ"):
                    continue
                mapped_tables.append(table)
                for day, temporary in temp_days.items():
                    cur.execute(f"SELECT COUNT(*) FROM {table} WHERE SAL_YMD = ?", (temporary,))
                    if cur.fetchone()[0]:
                        raise Exception(f"{table}에서 임시 매출일자 {temporary}가 이미 사용 중입니다.")
                    cur.execute(
                        f"UPDATE {table} A SET SAL_YMD = ? WHERE SAL_YMD = ? AND EXISTS ("
                        "SELECT 1 FROM OS_MASTER M WHERE M.SAL_YMD = A.SAL_YMD "
                        "AND M.SAL_SEQ = A.SAL_SEQ)",
                        (temporary, day)
                    )
            for table in mapped_tables:
                for old_day, seq, actual_day in moves:
                    cur.execute(
                        f"UPDATE {table} SET SAL_YMD = ? WHERE SAL_YMD = ? AND SAL_SEQ = ?",
                        (actual_day, temp_days[old_day], seq)
                    )
                for temporary in temp_days.values():
                    cur.execute(f"SELECT COUNT(*) FROM {table} WHERE SAL_YMD = ?", (temporary,))
                    if cur.fetchone()[0]:
                        raise Exception(f"{table}에 날짜 보정이 끝나지 않은 행이 있어 작업을 취소했습니다.")
                processed.append(table)

            # 매출번호가 없는 독립 테이블만 자체 시각으로 보정합니다.
            for table, timestamp_col in self.DATE_TABLES_WITH_TIMESTAMP:
                if table in mapped_tables or not self.relation_exists(cur, table):
                    continue
                if not self.field_exists(cur, table, "SAL_YMD") or not self.field_exists(cur, table, timestamp_col):
                    continue
                cur.execute(
                    f"UPDATE {table} SET SAL_YMD = REPLACE(SUBSTRING({timestamp_col} FROM 1 FOR 10), '-', '') "
                    f"WHERE SAL_YMD BETWEEN ? AND ? AND {timestamp_col} IS NOT NULL "
                    f"AND CHAR_LENGTH({timestamp_col}) >= 10",
                    (start_ymd, end_ymd)
                )
                processed.append(table)

            if self.relation_exists(cur, "OC_REGISTER") and self.field_exists(cur, "OC_REGISTER", "SAL_YMD"):
                date_field = None
                for candidate in ("OPEN_DT", "UPD_DT", "REG_DT"):
                    if self.field_exists(cur, "OC_REGISTER", candidate):
                        date_field = candidate
                        break
                if date_field:
                    cur.execute(
                        f"UPDATE OC_REGISTER SET SAL_YMD = REPLACE(SUBSTRING({date_field} FROM 1 FOR 10), '-', '') "
                        f"WHERE SAL_YMD BETWEEN ? AND ? AND {date_field} IS NOT NULL "
                        f"AND CHAR_LENGTH({date_field}) >= 10",
                        (start_ymd, end_ymd)
                    )
                    processed.append("OC_REGISTER")

            return source_count, processed, forced_days, forced_rows

        ok, result = self.execute_transaction("다중 매출일자 자동보정", action)
        if ok:
            count, tables, forced_days, forced_rows = result
            if not tables:
                QMessageBox.information(self, "확인", "선택한 범위의 매출일자가 이미 실제 매출 날짜와 일치합니다. 변경한 데이터가 없습니다.")
                return
            self.log_msg(f"처리 테이블: {', '.join(tables)}")
            if forced_days:
                self.log_msg(f"강제변경: 원본 날짜 {forced_days}일, 번호 필드 변경 {forced_rows}건")
            QMessageBox.information(
                self,
                "완료",
                f"다중 매출일자 보정이 완료되었습니다.\nOS_MASTER 범위 데이터 {count}건을 기준으로 처리했습니다."
                + (f"\n강제변경: {forced_days}일, 번호 필드 변경 {forced_rows}건" if forced_days else "")
                + "\n마감 집계 금액은 날짜별로 재계산하지 않았습니다. 마감 보고서를 확인하세요."
            )

# =============================================================================
# [Main Window Container]
# =============================================================================
class MetaManagerWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.hostname = socket.gethostname() or "Unknown"
        try:
            self.ip_address = socket.gethostbyname(self.hostname)
        except OSError:
            self.ip_address = "확인 불가"
        
        self.base_title = "메타 관리 프로그램 v1.47"
        self.ib_mini_window = None
        self.db_recovery_window = None
        self.db_recovery_process = None
        self.sales_repair_window = None
        self._ib_previous_quit_on_last_window_closed = None
        self.current_ping_text = "확인 중"
        self.disconnect_count = 0
        self.last_ping_connected = True
        
        self.setWindowTitle(self.base_title)
        icon_path = get_resource_path("MetaManager.ico")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        self.setFixedSize(MAIN_WINDOW_WIDTH, 700)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(10)
        top_container = QWidget()
        top_layout = QGridLayout(top_container)
        top_layout.setContentsMargins(0, 0, 0, 2)
        top_layout.setHorizontalSpacing(7)
        top_layout.setVerticalSpacing(8)
        top_container.setFixedSize(SINGLE_BUTTON_WIDTH * 5 + 7 * 4, 226)
        btn_style = (
            "QPushButton { background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #b9dce8,stop:1 #91bfd0); "
            "color:#173c51; font-weight:bold; border:1px solid #75a8bb; border-radius:7px; padding:4px 7px; "
            "font-size:12px; } "
            "QPushButton:hover { background:#c7e6ee; border-color:#5d96aa; } "
            "QPushButton:pressed { background:#83afc0; } "
            "QPushButton:disabled { background:#e4eaee; color:#83929c; border:1px solid #cbd5da; }"
        )
        # 관리자 암호가 필요한 버튼은 진한 청록과 밝은 테두리로 구분합니다.
        secure_btn_style = (
            "QPushButton { background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #4d8aa5,stop:1 #2e6b86); "
            "color:#ffffff; font-weight:bold; border:2px solid #9bcddd; border-radius:7px; padding:4px 7px; "
            "font-size:12px; } "
            "QPushButton:hover { background:#5c9bb4; border-color:#c0e1e9; } "
            "QPushButton:pressed { background:#285b73; } "
            "QPushButton:disabled { background:#e4eaee; color:#83929c; border:1px solid #cbd5da; }"
        )
        danger_btn_style = (
            "QPushButton { background-color:#cc4851; color:#ffffff; font-weight:bold; "
            "border:2px solid #9f3039; border-radius:7px; padding:4px 7px; font-size:12px; } "
            "QPushButton:hover { background-color:#dd5b64; } "
            "QPushButton:pressed { background-color:#a7353e; } "
            "QPushButton:disabled { background:#e4eaee; color:#83929c; border:1px solid #cbd5da; }"
        )
        
        # 한 칸은 같은 고정 폭, 두 칸은 한 칸 두 개와 사이 간격만큼 확보합니다.
        for column in range(5):
            top_layout.setColumnMinimumWidth(column, SINGLE_BUTTON_WIDTH)
        top_layout.setRowMinimumHeight(0, 26)
        for row in range(1, 5):
            top_layout.setRowMinimumHeight(row, 42)

        # 보조 기능은 첫 줄 오른쪽에서 나란히 표시합니다.
        utility_row = QHBoxLayout()
        utility_row.setContentsMargins(0, 0, 0, 0)
        utility_row.setSpacing(8)
        self.chk_always_top = QCheckBox("항상 위")
        self.chk_always_top.setStyleSheet("font-weight: bold; color: #2c3e50;")
        self.chk_always_top.stateChanged.connect(self.toggle_always_top)
        utility_row.addWidget(self.chk_always_top)

        self.btn_help = QPushButton("도움말(F1)")
        self.btn_help.setFixedSize(94, 26)
        self.btn_help.setStyleSheet("QPushButton { background-color:#4b809b; color:white; font-weight:bold; border:0; border-radius:5px; padding:2px 6px; font-size:11px; } QPushButton:hover { background-color:#5c93ad; }")
        self.btn_help.setShortcut("F1")
        self.btn_help.clicked.connect(self.show_help)
        utility_row.addWidget(self.btn_help)
        self.btn_main_connect = QPushButton("메인 수동연결")
        self.btn_main_connect.setFixedSize(94, 26)
        self.btn_main_connect.setStyleSheet(self.btn_help.styleSheet())
        self.btn_main_connect.setToolTip("메인 포스의 컴퓨터명 또는 IP로 MPOS_SVR에 연결합니다.")
        self.btn_main_connect.clicked.connect(self.handle_main_connection_button)
        utility_row.addWidget(self.btn_main_connect)
        top_layout.addLayout(utility_row, 0, 3, 1, 2, Qt.AlignRight)

        # 1열: 인증변경 / 매출누락수정 / 매출일자 변경 / 개점날짜 변경 / IB 미니
        self.btn_auth = QPushButton("인증변경"); self.btn_auth.setStyleSheet(secure_btn_style); self.btn_auth.setToolTip("관리자 암호 필요"); self.btn_auth.clicked.connect(lambda: self.check_pw_and_switch(0))
        self.btn_recover = QPushButton("옵션누락 복구"); self.btn_recover.setStyleSheet(btn_style); self.btn_recover.clicked.connect(self.run_option_recovery)
        self.btn_open_date = QPushButton("개점날짜 변경"); self.btn_open_date.setStyleSheet(secure_btn_style); self.btn_open_date.setToolTip("관리자 암호 필요"); self.btn_open_date.clicked.connect(lambda: self.check_pw_and_switch(1))
        self.btn_product_fix = QPushButton("상품코드 정리"); self.btn_product_fix.setStyleSheet(btn_style); self.btn_product_fix.clicked.connect(self.run_product_cleanup)
        self.btn_sales_recover = QPushButton("매출누락수정"); self.btn_sales_recover.setStyleSheet(secure_btn_style); self.btn_sales_recover.setToolTip("관리자 암호 필요"); self.btn_sales_recover.clicked.connect(lambda: self.check_pw_and_switch(4))

        # 2열: DB에러 복구 / 옵션누락 복구 / 상품코드 정리 / 상품별인쇄설정 누락복구(두 칸)
        self.btn_cleanup = QPushButton("디스크정리"); self.btn_cleanup.setStyleSheet(btn_style); self.btn_cleanup.clicked.connect(lambda: self.switch_screen(2))
        self.btn_db_repair = QPushButton("DB에러 복구"); self.btn_db_repair.setStyleSheet(btn_style); self.btn_db_repair.clicked.connect(self.open_mpos_recovery)
        self.btn_device_link_recovery = QPushButton("상품별인쇄설정 누락복구")
        self.btn_device_link_recovery.setStyleSheet(btn_style)
        self.btn_device_link_recovery.clicked.connect(self.run_device_link_recovery)
        self.btn_ib_mini = QPushButton("IB 미니"); self.btn_ib_mini.setStyleSheet(secure_btn_style); self.btn_ib_mini.setToolTip("관리자 암호 필요"); self.btn_ib_mini.clicked.connect(self.check_pw_and_run_ib)

        # 3열: 클리어 / 테이블 락 제거 / 그룹 강제취소 / 키오스크 키맵 정리 / 디스크정리
        self.btn_clear = QPushButton("인증 클리어")
        self.btn_clear.setStyleSheet(btn_style)
        self.btn_clear.clicked.connect(lambda: self.switch_screen(7))

        self.btn_table_unlock = QPushButton("테이블 락 제거")
        self.btn_table_unlock.setStyleSheet(btn_style)
        self.btn_table_unlock.clicked.connect(
            lambda: self.open_admin_feature("table_unlock")
        )

        self.btn_group_cancel = QPushButton("그룹 강제취소")
        self.btn_group_cancel.setStyleSheet(btn_style)
        self.btn_group_cancel.clicked.connect(
            lambda: self.open_admin_feature("group_cancel")
        )

        self.btn_kiosk_cleanup = QPushButton("키오스크 키맵 정리")
        self.btn_kiosk_cleanup.setStyleSheet(btn_style)
        self.btn_kiosk_cleanup.clicked.connect(
            lambda: self.open_admin_feature("kiosk_cleanup")
        )

        self.btn_sales_date_change = QPushButton("매출일자 변경")
        self.btn_sales_date_change.setStyleSheet(secure_btn_style)
        self.btn_sales_date_change.setToolTip("관리자 암호 필요")
        self.btn_sales_date_change.clicked.connect(
            lambda: self.check_pw_and_open_admin_feature("sales_date")
        )

        # 4열: 선후불 변경 / 간편결제 수정 / DB삭제
        self.btn_payment_mode = QPushButton("선후불 변경")
        self.btn_payment_mode.setStyleSheet(btn_style)
        self.btn_payment_mode.clicked.connect(
            lambda: self.open_admin_feature("payment_mode")
        )

        self.btn_simple_payment = QPushButton("간편결제 수정")
        self.btn_simple_payment.setStyleSheet(secure_btn_style)
        self.btn_simple_payment.setToolTip("관리자 암호 필요")
        self.btn_simple_payment.clicked.connect(lambda: self.check_pw_and_switch(6))

        self.btn_make_blank_db = QPushButton("DB삭제")
        self.btn_make_blank_db.setStyleSheet(danger_btn_style)
        self.btn_make_blank_db.setToolTip("관리자 암호 필요")
        self.btn_make_blank_db.clicked.connect(lambda: self.check_pw_and_switch(5))

        self.btn_partial_cancel = QPushButton("분할결제 일부취소 정리")
        self.btn_partial_cancel.setStyleSheet(secure_btn_style)
        self.btn_partial_cancel.setToolTip("관리자 암호 필요 · 분할결제 일부취소 정리기 v0.3.4")
        self.btn_partial_cancel.clicked.connect(self.check_pw_and_open_sales_repair)

        top_layout.addWidget(self.btn_auth, 1, 0)
        top_layout.addWidget(self.btn_sales_recover, 1, 1)
        top_layout.addWidget(self.btn_sales_date_change, 1, 2)
        top_layout.addWidget(self.btn_open_date, 1, 3)
        top_layout.addWidget(self.btn_ib_mini, 1, 4)

        top_layout.addWidget(self.btn_db_repair, 2, 0)
        top_layout.addWidget(self.btn_recover, 2, 1)
        top_layout.addWidget(self.btn_product_fix, 2, 2)
        top_layout.addWidget(self.btn_device_link_recovery, 2, 3, 1, 2)

        top_layout.addWidget(self.btn_clear, 3, 0)
        top_layout.addWidget(self.btn_table_unlock, 3, 1)
        top_layout.addWidget(self.btn_group_cancel, 3, 2)
        top_layout.addWidget(self.btn_kiosk_cleanup, 3, 3)
        top_layout.addWidget(self.btn_cleanup, 3, 4)

        top_layout.addWidget(self.btn_payment_mode, 4, 0)
        top_layout.addWidget(self.btn_simple_payment, 4, 1)
        top_layout.addWidget(self.btn_make_blank_db, 4, 2)
        top_layout.addWidget(self.btn_partial_cancel, 4, 3, 1, 2)

        for button in (self.btn_auth, self.btn_sales_recover, self.btn_sales_date_change,
                       self.btn_open_date, self.btn_ib_mini, self.btn_db_repair,
                       self.btn_recover, self.btn_product_fix, self.btn_device_link_recovery,
                       self.btn_clear, self.btn_table_unlock, self.btn_group_cancel,
                       self.btn_kiosk_cleanup, self.btn_cleanup, self.btn_payment_mode,
                       self.btn_simple_payment, self.btn_make_blank_db, self.btn_partial_cancel):
            button.setFixedHeight(40)

        main_layout.addWidget(top_container)

        self.stack = QStackedWidget()
        self.auth_panel = AuthPanel(); self.stack.addWidget(self.auth_panel)             # 0
        self.opendate_panel = OpenDatePanel(); self.stack.addWidget(self.opendate_panel) # 1
        self.cleanup_panel = DiskCleanupPanel(); self.stack.addWidget(self.cleanup_panel) # 2
        self.firebird_panel = FirebirdPanel(); self.stack.addWidget(self.firebird_panel) # 3
        self.sales_panel = MakeEmptyDBPanel(); self.stack.addWidget(self.sales_panel)     # 4
        self.blank_db_panel = MakeBlankDBPanel(); self.stack.addWidget(self.blank_db_panel) # 5
        self.simple_payment_panel = SimplePaymentPanel()
        self.stack.addWidget(self.simple_payment_panel)                                  # 6
        self.registry_clear_panel = RegistryClearPanel()
        self.stack.addWidget(self.registry_clear_panel)                                  # 7
        self.admin_tools_panel = AdminToolsPanel()
        self.stack.addWidget(self.admin_tools_panel)                                       # 8 (독립 관리자 기능 화면)
        self.home_panel = QWidget()
        home_layout = QVBoxLayout(self.home_panel)
        home_layout.setContentsMargins(18, 5, 18, 8)
        home_layout.setSpacing(7)
        home_layout.addStretch(1)
        home_message = QLabel("필요한 작업을 위 버튼에서 선택하세요.")
        home_message.setAlignment(Qt.AlignCenter)
        home_message.setFixedHeight(38)
        home_message.setFixedWidth(360)
        home_message.setStyleSheet(
            "QLabel { color:#27536b; background:#f0f7fa; border:1px solid #c8dfe8; "
            "border-left:4px solid #6fa8bd; border-radius:8px; "
            "font-size:14px; font-weight:600; padding:5px 10px; }"
        )
        home_layout.addWidget(home_message, 0, Qt.AlignHCenter)
        home_layout.addStretch(1)
        status_box = QGroupBox("Firebird 현황 (현재 PC)")
        status_box.setStyleSheet("QGroupBox { color:#2c3e50; font-weight:bold; border:1px solid #d7e1e8; border-radius:5px; margin-top:8px; padding-top:8px; }")
        status_grid = QGridLayout(status_box)
        status_grid.setContentsMargins(12, 7, 12, 6)
        status_grid.setHorizontalSpacing(16)
        status_grid.setVerticalSpacing(5)
        status_grid.setColumnStretch(0, 1)
        status_grid.setColumnStretch(1, 1)
        self.home_firebird_labels = {}
        for index, (key, caption) in enumerate((
            ("server", "Server 서비스"), ("guardian", "Guardian 서비스"),
            ("fbserver", "fbserver 프로세스"), ("fbguard", "fbguard 프로세스"),
        )):
            item = QWidget()
            item_layout = QHBoxLayout(item)
            item_layout.setContentsMargins(0, 0, 0, 0)
            item_layout.setSpacing(4)
            dot = QLabel("●")
            dot.setStyleSheet("color:#168653; font-size:12px;")
            name = QLabel(caption)
            name.setStyleSheet("color:#171d25; font-size:12px;")
            name.setFixedWidth(124)
            colon = QLabel(":")
            colon.setStyleSheet("color:#171d25; font-size:12px;")
            label = QLabel("확인 중")
            label.setStyleSheet("color:#e00000; font-size:12px; font-weight:bold;")
            item_layout.addWidget(dot)
            item_layout.addWidget(name)
            item_layout.addWidget(colon)
            item_layout.addWidget(label)
            item_layout.addStretch(1)
            status_grid.addWidget(item, index // 2, index % 2)
            self.home_firebird_labels[key] = label
        home_layout.addWidget(status_box)
        self.home_service_job = None
        self._close_after_home_status = False
        self.home_service_timer = QTimer(self)
        self.home_service_timer.setInterval(5000)
        self.home_service_timer.timeout.connect(self.refresh_home_firebird_status)
        self.stack.addWidget(self.home_panel)                                              # 9 (기본 안내 화면)
        
        main_layout.addWidget(self.stack, 1)
        self.status_bar = QStatusBar(); self.setStatusBar(self.status_bar)
        self.status_bar.setStyleSheet("QStatusBar { background-color:#f0f0f0; border-top:1px solid #ccc; color:#000; font-size:12px; }")
        self.ip_label = QLabel(f"IP: {self.ip_address} /")
        self.ip_label.setStyleSheet("color:#253242; padding-left:8px;")
        self.info_label = QPushButton(f"내컴퓨터명: {self.hostname}")
        self.info_label.setFlat(True)
        self.info_label.setToolTip(f"{self.hostname}\n클릭하면 컴퓨터명이 클립보드에 복사됩니다.")
        self.info_label.setCursor(Qt.PointingHandCursor)
        self.info_label.setStyleSheet(
            "QPushButton{color:#326884; font-weight:bold; text-align:left; border:0; padding:2px 4px;} "
            "QPushButton:hover{color:#4b85a0; text-decoration:underline;} "
            "QPushButton:pressed{color:#254e64;}"
        )
        self.info_label.clicked.connect(self.copy_hostname_to_clipboard)

        self.db_target_label = QLabel("DB: 로컬")
        self.db_target_label.setStyleSheet("color:#315f78; font-weight:bold; padding:0 5px;")
        self.db_target_label.setToolTip("이 프로그램의 DB 연결 대상입니다.")

        self.timer_label = ClickableLabel("자동 종료: 05:00")
        self.timer_label.setStyleSheet("color: #e74c3c; font-weight: bold; padding: 0 10px;")
        self.timer_label.setCursor(Qt.PointingHandCursor)
        self.timer_label.setToolTip("클릭하면 자동 종료 시간이 5분으로 갱신됩니다.")
        self.timer_label.clicked.connect(self.refresh_auto_close_timer)
        self.status_bar.addWidget(self.ip_label)
        self.status_bar.addWidget(self.info_label, 1)
        self.status_bar.addPermanentWidget(self.db_target_label)
        self.status_bar.addPermanentWidget(self.timer_label)
        self.remaining_seconds = 300
        self._auto_close_was_busy = False
        self.auto_close_timer = QTimer(self)
        self.auto_close_timer.timeout.connect(self.update_timer)
        self.auto_close_timer.start(1000)
        self.runner = None; self.cleanup_worker = None; self.product_worker = None; self.recovery_worker = None
        self.option_update_worker = None
        self.option_update_status = ""
        self.option_update_message = ""
        self.device_link_worker = None
        self.auth_panel.req_stop_timer.connect(self.stop_timer); self.auth_panel.req_start_timer.connect(self.start_timer)
        
        self.ping_worker = PingWorker()
        self.ping_worker.ping_signal.connect(self.update_title_ping)
        self.ping_worker.start()
        
        self.title_timer = QTimer(self)
        self.title_timer.timeout.connect(self.refresh_title_bar)
        self.title_timer.start(1000)
        self.refresh_title_bar()

        self.switch_screen(9)

    # [NEW] Hostname Copy Function
    def keyPressEvent(self, event):
        if event.key() == Qt.Key_F1:
            self.show_help()
            return
        super().keyPressEvent(event)

    def show_help(self):
        help_text = """
[기본 정보]
- 상단 제목 표시줄: 현재 시간과 인터넷 Ping 상태를 표시합니다.
- 프로그램 아이콘: 수리 공구 모양 아이콘이 창과 EXE에 표시됩니다.
- 하단 상태 표시줄: 현재 IP 주소와 내 컴퓨터명을 표시합니다.
- 하단의 내컴퓨터명 버튼을 클릭하면 컴퓨터명만 클립보드에 복사됩니다. IP 조회가 실패해도 컴퓨터명 복사는 가능합니다.
- 자동 종료: 5분 타이머가 작동하며, 다른 기능 화면으로 전환하거나 우측 하단 카운트를 클릭하면 5분으로 갱신됩니다.
- 통합 복구·정리 창을 사용하거나 DB 복구·옵션 복구·상품코드 정리·디스크정리 등 긴 작업 중에는 자동 종료가 일시 중지됩니다.
- 버튼 색상: 연한 푸른 글라스는 일반 기능, 밝은 테두리의 진한 청색은 관리자 인증 기능, 빨강은 DB삭제입니다.
- 항상 위: 첫 줄 오른쪽 체크박스를 선택하면 프로그램 화면을 다른 창보다 항상 위에 유지합니다.
- 도움말(F1): 첫 줄 오른쪽 버튼 또는 F1 키로 엽니다.
- 메인 수동연결: 메인 포스의 컴퓨터명 또는 IP를 입력하면 해당 서버의 MPOS_SVR 별칭으로 접속합니다. 연결 확인 후 버튼이 빨간색 연결 끊기로 바뀝니다.
- 연결 끊기를 누르거나 프로그램을 재시작하면 로컬 DB로 돌아갑니다. 원격 연결 실패 시에는 로컬 DB로 자동 전환하지 않습니다.
- DB 파일 백업·로컬 서비스·별도 연결이 필요한 인증변경, 매출누락수정, DB에러 복구, IB 미니, 인증 클리어, DB삭제, 분할결제 일부취소 정리는 메인연결 상태에서 사용할 수 없습니다.
- 기능 버튼은 여백을 둔 네 줄로 배치되어 있습니다. 진한 주황색은 관리자 암호가 필요한 기능입니다.
- 첫 화면: 간단한 안내와 Firebird 서비스·프로세스 현황을 정렬해 표시합니다. 상태 글씨는 정상일 때 녹색, 중지·확인 실패일 때 빨간색입니다.
- Firebird 현황은 최신 MPOS DB 복구 도구의 조회 방식으로 자동 갱신됩니다. 상세 작업은 DB에러 복구 버튼에서 시작합니다.
- 확인 팝업의 장식 물음표를 제거했고, 예·아니요·확인·취소 버튼을 한글로 표시합니다.

[버튼 기능 안내]

1. 인증변경
   - DB와 Windows에 현재 인증된 정보를 확인하고 변경합니다.

2. 매출누락수정
   - 총매출이 0원으로 나오거나 분홍색 오류가 표시될 때 누락 매출정보를 복구합니다.
   - 작업 전 DB 파일 복사본을 만들지만, Firebird가 사용 중인 DB는 복사만으로 일관성이 보장되지 않습니다.

3. 매출일자 변경
   - 다중 날짜 자동보정은 OS_MASTER.SAL_DT 실제 날짜에 맞춰 관련 매출 행을 한 트랜잭션으로 옮깁니다.
   - 강제변경을 체크하면 충돌하는 원본 날짜의 SAL_SEQ와 연결 SEQ를 100 접두로 함께 재번호합니다.
   - 포스 날짜가 틀어져 SAL_DT까지 미래로 찍힌 매출은 지정 날짜 변경 + 강제변경으로 옮기세요. SAL_DT도 함께 맞춥니다.
   - 연쇄 충돌은 1001·1002 접두로 구분하고, 범위 초과·중복 시 전체 작업을 취소합니다.
   - OC_REGISTER 등 마감 집계 금액은 날짜별로 재계산하지 않으므로 마감 보고서를 별도로 확인해야 합니다.
   - 화면 진입 시 관리자 암호 확인이 필요합니다.

4. 개점날짜 변경
   - IB 미니에서 확인·수정하던 개점날짜 정보를 쉽게 변경합니다.

5. IB 미니
   - 별도 파일 없이 MetaManager 안에 내장된 IB 미니 v1.69를 엽니다.
   - IB 미니를 닫으면 MetaManager 화면으로 복귀합니다.

6. DB에러 복구
   - MPOS DB 점검·복구 v0.41 창을 엽니다.
   - 검사, 자동 복구, 기존 백업 복원과 Firebird 서비스 상태 확인은 해당 창에서 진행합니다.
   - 복구 전 POS 종료와 DB 백업 상태를 확인하세요.

7. 옵션누락 복구
   - 온라인 옵션설정과 현재 옵션설정의 실제 내용을 비교합니다.
   - 내용이 같으면 추가 안내창 없이 즉시 옵션 복구를 진행합니다.
   - 내용이 다르면 업데이트 안내창을 한 번 표시하고, 확인 후 옵션설정을 갱신하여 적용합니다.
   - 온라인 확인 실패 시 사용자 확인 후 기존 옵션설정으로 계속할 수 있습니다.
   - 기존 일부 POS 설정값은 복구 후 다시 반영합니다.

8. 상품코드 정리
   - PI_MASTER의 상품 SEQ 중복과 PI_1의 대분류 SEQ 중복을 함께 정리합니다.
   - 두 테이블은 한 트랜잭션으로 처리되며, 어느 한쪽이라도 실패하면 전체 변경을 취소합니다.

9. 상품별인쇄설정 누락복구
   - PI_MASTER에는 있으나 SS_DEVICE_LINK에 없는 상품을 생성합니다.
   - PRODCD 중복은 상품별 1건만 남도록 정리합니다.

10. 인증 클리어
   - Windows 32비트 인증 레지스트리 키를 삭제합니다.

11. 테이블 락 제거
   - OS_TABLE_LOCK에 남은 전체 테이블 락을 해제합니다.

12. 그룹 강제취소
   - 그룹 설정이 남은 테이블을 검색하여 그룹정보와 테이블 락을 해제합니다.
   - 검색 결과가 많으면 목록에 스크롤이 자동으로 표시됩니다.

13. 키오스크 키맵 정리
   - 잘못 연결되거나 중복된 키오스크 키맵 데이터를 정리합니다.

14. 디스크정리
   - 숨김 폴더를 포함해 C:\\Users의 모든 사용자 프로필 임시 파일을 정리합니다.
   - AppData\\Local 및 LocalLow의 Adobe와 Melon 폴더를 삭제합니다.
   - 접근 거부 시 대상 폴더에 한해 권한을 보강하고, 사용 중인 파일은 재부팅 삭제로 예약합니다.
   - 정리 중지 버튼을 누르면 현재 파일 처리가 끝난 뒤 안전하게 중지합니다.
   - WinSxS, Package Cache, Windows Logs는 시스템 안전을 위해 직접 삭제하지 않습니다.

15. 선후불 변경
   - POS를 선택하면 현재 선불제·후불제 여부를 DB에서 자동 조회합니다.
   - OP_IDX 001/002가 누락·중복되거나 정상 조합이 아니면 비정상 설정으로 표시합니다.
   - 값 조합만 비정상인 경우 변경할 선불제 또는 후불제를 직접 선택해 정상화할 수 있습니다.
   - 001/002 행 자체가 누락·중복된 경우 옵션누락 복구 후 다시 확인하세요.

16. 간편결제 수정
   - DC_CODE 기능 목록을 확인하고 CM_TERMINAL 연결값을 등록·수정·삭제합니다.
   - 기능명은 한글, 숫자, 영문 순으로 정렬됩니다.

17. DB삭제
   - 선택한 제외 항목은 유지하고 나머지 주요 DB 정보를 삭제합니다.
   - 작업 전 DB 파일 복사본을 만듭니다. 사용 중인 DB의 복사본은 별도 검증이 필요합니다.

18. 분할결제 일부취소 정리
   - 통합된 분할결제 매출 복구 v0.3.4 창을 엽니다.
   - 영수증 조회에서 정상·취소 결제를 확인한 뒤 전체 DB 백업과 별도 확인을 거쳐 취소 결제를 정리합니다.
   - 주문 상세는 변경하지 않으며, 복구 뒤 동기화 결과를 확인해야 합니다.

[관리자 암호 버튼]
- 인증변경, 매출누락수정, 매출일자 변경, 개점날짜 변경, IB 미니, 간편결제 수정, 분할결제 일부취소 정리는 진한 청색과 밝은 굵은 테두리로 표시됩니다. DB삭제는 빨간색입니다.
- 위 버튼은 실행 전에 관리자 암호를 확인합니다.

[Firebird 상태 모니터링]
- Server 서비스, Guardian 서비스, fbserver 프로세스, fbguard 프로세스의 상태를 표시합니다.
- 서비스 상태 확인 실패 시 sc query 방식으로 한 번 더 확인합니다.
""".strip()

        dlg = QDialog(self)
        dlg.setWindowTitle("도움말")
        dlg.setFixedSize(610, 520)

        layout = QVBoxLayout(dlg)
        layout.setContentsMargins(12, 12, 12, 10)
        layout.setSpacing(8)

        text = KoreanTextEdit()
        text.setReadOnly(True)
        text.setPlainText(help_text)
        text.setStyleSheet("font-size: 12px; padding: 8px;")
        layout.addWidget(text)

        btn_close = QPushButton("닫기")
        btn_close.setFixedSize(84, 30)
        btn_close.setStyleSheet("QPushButton{background:#4a819c; color:white; border:0; border-radius:5px; font-weight:bold;} QPushButton:hover{background:#5a93ac;}")
        btn_close.clicked.connect(dlg.accept)
        layout.addWidget(btn_close, 0, Qt.AlignRight)

        dlg.exec_()

    def _db_target_change_blocked(self):
        if self.is_critical_operation_running() or any(
            window is not None and window.isVisible()
            for window in (self.db_recovery_window, self.sales_repair_window, self.ib_mini_window)
        ):
            QMessageBox.information(self, "작업 진행 중", "열려 있는 작업을 마친 뒤 DB 연결 대상을 바꾸세요.")
            return True
        return False

    def handle_main_connection_button(self):
        if get_session_db_host():
            if self._db_target_change_blocked():
                return
            set_session_db_host(None)
            self._refresh_db_target_ui()
            self.switch_screen(9)
            self.reset_timer()
            self.status_bar.showMessage("메인 연결을 끊고 이 PC의 DB로 돌아왔습니다.", 3500)
            return
        self.open_main_connection_dialog()

    def open_main_connection_dialog(self):
        if self._db_target_change_blocked():
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("메인 수동연결")
        dialog.setFixedSize(348, 198)
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(18, 15, 18, 14)
        layout.setSpacing(9)

        guide = QLabel("메인 포스의 컴퓨터명 또는 IP를 입력하세요.\n서버의 MPOS_SVR 별칭에 연결합니다.")
        guide.setStyleSheet("color:#27475b; font-size:12px;")
        layout.addWidget(guide)

        host_input = QLineEdit()
        host_input.setPlaceholderText("예: MAIN-POS 또는 192.168.0.10")
        host_input.setText(get_session_db_host() or "")
        host_input.setFixedWidth(300)
        host_input.setMinimumHeight(32)
        host_input.setStyleSheet("QLineEdit{border:1px solid #8eb4c6; border-radius:5px; padding:5px 8px; background:white; color:#173c51;}")
        layout.addWidget(host_input)

        status = QLabel("연결은 프로그램을 종료할 때까지 유지됩니다.")
        status.setWordWrap(True)
        status.setFixedHeight(35)
        status.setStyleSheet("color:#66798b; font-size:11px;")
        layout.addWidget(status)

        buttons = QHBoxLayout()
        buttons.addStretch(1)
        cancel = QPushButton("취소")
        connect = QPushButton("연결")
        for button in (cancel, connect):
            button.setFixedSize(80, 30)
        cancel.setStyleSheet("QPushButton{background:#748b9b; color:white; border:0; border-radius:5px; font-weight:bold;}")
        connect.setStyleSheet("QPushButton{background:#3f7894; color:white; border:0; border-radius:5px; font-weight:bold;} QPushButton:hover{background:#5089a4;}")
        cancel.clicked.connect(dialog.reject)

        def try_connect():
            try:
                host = validate_main_db_host(host_input.text())
            except ValueError as error:
                status.setText(str(error))
                status.setStyleSheet("color:#c0392b; font-size:11px;")
                return
            connect.setEnabled(False)
            status.setText(f"{host}:MPOS_SVR 연결 확인 중...")
            status.setStyleSheet("color:#315f78; font-size:11px;")
            status.repaint()
            QApplication.setOverrideCursor(Qt.WaitCursor)
            try:
                try:
                    success, message = probe_main_db_host(host)
                except Exception as error:
                    success, message = False, _sanitize_db_error(error)
            finally:
                QApplication.restoreOverrideCursor()
                connect.setEnabled(True)
            if not success:
                status.setText("연결 실패: " + message[:180])
                status.setStyleSheet("color:#c0392b; font-size:11px;")
                return
            set_session_db_host(host)
            self._refresh_db_target_ui()
            self.switch_screen(9)
            self.reset_timer()
            dialog.accept()

        connect.clicked.connect(try_connect)
        host_input.returnPressed.connect(try_connect)
        buttons.addWidget(cancel)
        buttons.addWidget(connect)
        layout.addLayout(buttons)
        host_input.setFocus()
        dialog.exec_()

    def _refresh_db_target_ui(self):
        host = get_session_db_host()
        label = f"DB: {host[:16]}{'…' if len(host) > 16 else ''}" if host else "DB: 로컬"
        self.db_target_label.setText(label)
        self.db_target_label.setToolTip(f"연결 대상: {host}:MPOS_SVR" if host else "연결 대상: 이 PC의 MPOS_SVR")
        self.btn_main_connect.setText("연결 끊기" if host else "메인 수동연결")
        self.btn_main_connect.setStyleSheet(
            "QPushButton{background:#c34b5a; color:white; font-weight:bold; border:0; border-radius:5px; padding:2px 6px; font-size:11px;} "
            "QPushButton:hover{background:#d35b6a;} QPushButton:pressed{background:#a83a49;}"
            if host else self.btn_help.styleSheet()
        )
        self.btn_main_connect.setToolTip(
            f"현재 연결: {host}:MPOS_SVR · 클릭하면 즉시 연결을 끊고 로컬 DB로 돌아갑니다." if host
            else "메인 포스의 컴퓨터명 또는 IP로 MPOS_SVR에 연결합니다."
        )
        local_only = (
            (self.btn_auth, "인증변경"), (self.btn_sales_recover, "매출누락수정"),
            (self.btn_db_repair, "DB에러 복구"), (self.btn_ib_mini, "IB 미니"),
            (self.btn_clear, "인증 클리어"), (self.btn_make_blank_db, "DB삭제"),
            (self.btn_partial_cancel, "분할결제 일부취소 정리"),
        )
        for button, name in local_only:
            button.setEnabled(not host)
            button.setToolTip(
                f"{name}은 현재 PC의 DB 파일 또는 별도 연결을 사용하므로 메인연결 중에는 사용할 수 없습니다."
                if host else ("관리자 암호 필요" if name in (
                    "인증변경", "매출누락수정", "IB 미니", "DB삭제", "분할결제 일부취소 정리") else "")
            )

    def _deny_remote_local_only(self, name):
        if get_session_db_host():
            QMessageBox.information(self, "로컬 전용 기능", f"{name}은 메인연결 상태에서 사용할 수 없습니다.\n연결 끊기 버튼을 누르면 로컬 연결로 돌아옵니다.")
            return True
        return False
    
    def copy_hostname_to_clipboard(self):
        try:
            clipboard = QApplication.clipboard()
            clipboard.setText(self.hostname, clipboard.Clipboard)
            if clipboard.text(clipboard.Clipboard) != self.hostname:
                raise RuntimeError("클립보드 확인 실패")
        except Exception as exc:
            self.status_bar.showMessage(f"컴퓨터명 복사 실패: {safe_err_msg(exc)}", 5000)
            QMessageBox.warning(self, "복사 실패", "컴퓨터명을 복사하지 못했습니다. 다시 시도하세요.")
            return
        self.status_bar.showMessage(f"컴퓨터명 복사 완료: {self.hostname}", 3500)

    def refresh_auto_close_timer(self):
        """하단 자동 종료 시간을 클릭하면 즉시 5분으로 갱신합니다."""
        self.reset_timer()
        self.status_bar.showMessage("자동 종료 시간이 5분으로 갱신되었습니다.", 2000)
        write_debug("Auto close timer refreshed by user click")

    # [NEW] Toggle Always on Top
    def toggle_always_top(self, state):
        write_debug(f"Always on Top Toggled: {state == Qt.Checked}", force=True)
        if state == Qt.Checked:
            self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)
        else:
            self.setWindowFlags(self.windowFlags() & ~Qt.WindowStaysOnTopHint)
        # Qt는 창 플래그 변경 시 창을 숨기므로 즉시 다시 표시합니다.
        self.show()

    def update_title_ping(self, ping_text):
        self.current_ping_text = str(ping_text)

        ping_lower = self.current_ping_text.lower()
        is_disconnected = (
            "timeout" in ping_lower or
            "error" in ping_lower or
            "실패" in ping_lower or
            "끊김" in ping_lower
        )

        # 정상 상태였다가 Timeout/Error로 바뀌는 순간만 끊김 1회 증가
        if is_disconnected and self.last_ping_connected:
            self.disconnect_count += 1

        self.last_ping_connected = not is_disconnected
        self.refresh_title_bar()

    def refresh_title_bar(self):
        now_text = datetime.datetime.now().strftime("%H:%M:%S")
        new_title = f"{self.base_title}    -    [ 현재시간: {now_text} ]    [ 인터넷: {self.current_ping_text} ]    [ 끊김: {self.disconnect_count}회 ]"
        self.setWindowTitle(new_title)

    def check_pw_and_switch(self, index):
        if get_session_db_host() and index in (0, 4, 5, 7):
            self._deny_remote_local_only("선택한 기능")
            return
        if self._deny_new_work_while_busy():
            return
        pwd_dlg = PasswordDialog()
        if pwd_dlg.exec_() == QDialog.Accepted:
            if is_admin_password(pwd_dlg.get_pw()):
                write_debug(f"Internal Auth Success. Switching to tab {index}")
                self.switch_screen(index)
            else:
                write_debug("Internal Auth Failed")
                QMessageBox.warning(self, "경고", "암호가 틀렸습니다.")

    def open_admin_feature(self, feature_key):
        """선택한 관리자 기능을 독립 화면으로 엽니다."""
        if self._deny_new_work_while_busy():
            return
        self.admin_tools_panel.show_feature(feature_key, load_data=False)
        self.switch_screen(8)

    def check_pw_and_open_admin_feature(self, feature_key):
        """중요 관리자 기능은 관리자 인증 후 화면을 엽니다."""
        if self._deny_new_work_while_busy():
            return
        pwd_dlg = PasswordDialog()
        if pwd_dlg.exec_() == QDialog.Accepted:
            if is_admin_password(pwd_dlg.get_pw()):
                write_debug(
                    f"Internal Auth Success. Opening admin feature: {feature_key}"
                )
                self.open_admin_feature(feature_key)
            else:
                write_debug(
                    f"Internal Auth Failed. Admin feature: {feature_key}"
                )
                QMessageBox.warning(self, "경고", "암호가 틀렸습니다.")

    def open_mpos_recovery(self):
        """Launch the verified v0.41 recovery distribution in its own Qt process."""
        if self._deny_remote_local_only("DB에러 복구"):
            return
        try:
            if not self.switch_screen(9):
                return
            if self.db_recovery_process is not None and self.db_recovery_process.poll() is None:
                QMessageBox.information(self, "DB에러 복구", "복구 도구가 이미 실행 중입니다.")
                return
            exe_path = get_resource_path("MposDbRecovery_v0.41.exe")
            if not os.path.isfile(exe_path):
                raise FileNotFoundError("MPOS DB 복구 v0.41 실행 파일이 없습니다.")
            digest = hashlib.sha256()
            with open(exe_path, "rb") as recovery_file:
                for chunk in iter(lambda: recovery_file.read(1024 * 1024), b""):
                    digest.update(chunk)
            if digest.hexdigest() != RECOVERY_V041_SHA256:
                raise RuntimeError("MPOS DB 복구 v0.41 실행 파일 검증에 실패했습니다.")
            child_env = os.environ.copy()
            for key in ("QT_PLUGIN_PATH", "QT_QPA_PLATFORM_PLUGIN_PATH", "QT_QPA_PLATFORM",
                        "QT_QPA_FONTDIR", "PYTHONPATH", "PYTHONHOME", "_MEIPASS2"):
                child_env.pop(key, None)
            self.db_recovery_process = subprocess.Popen(
                [exe_path], cwd=os.path.dirname(exe_path), env=child_env
            )
            self.reset_timer()
        except Exception as exc:
            QMessageBox.critical(self, "DB에러 복구", f"복구 도구를 열지 못했습니다.\n\n{safe_err_msg(exc)}")

    def check_pw_and_open_sales_repair(self):
        if self._deny_remote_local_only("분할결제 일부취소 정리"):
            return
        if self._deny_new_work_while_busy():
            return
        pwd_dlg = PasswordDialog()
        if pwd_dlg.exec_() != QDialog.Accepted:
            return
        if not is_admin_password(pwd_dlg.get_pw()):
            QMessageBox.warning(self, "경고", "암호가 틀렸습니다.")
            return
        self.open_sales_repair()

    def open_sales_repair(self):
        """Open the bundled v0.3.4 split-payment repair UI."""
        if self._deny_remote_local_only("분할결제 일부취소 정리"):
            return
        try:
            if not self.switch_screen(9):
                return
            if self.sales_repair_window is None:
                from sales_repair.MetaSalesRepair import MainWindow as SalesRepairWindow
                window = SalesRepairWindow()
                window.setAttribute(Qt.WA_DeleteOnClose, True)
                window.closed.connect(lambda: setattr(self, "sales_repair_window", None))
                self.sales_repair_window = window
            self.sales_repair_window.show()
            self.sales_repair_window.raise_()
            self.sales_repair_window.activateWindow()
            self.reset_timer()
        except Exception as exc:
            QMessageBox.critical(self, "분할결제 일부취소 정리", f"정리 도구를 열지 못했습니다.\n\n{safe_err_msg(exc)}")

    # 관리자 인증 후 내장 IB 미니 창 실행
    def check_pw_and_run_ib(self):
        if self._deny_remote_local_only("IB 미니"):
            return
        if self.cleanup_panel.worker and self.cleanup_panel.worker.isRunning():
            QMessageBox.information(
                self,
                "작업 진행 중",
                "디스크 정리가 진행 중입니다. 정리 완료 후 IB 미니를 실행하세요."
            )
            return

        pwd_dlg = PasswordDialog()
        if pwd_dlg.exec_() == QDialog.Accepted:
            if is_admin_password(pwd_dlg.get_pw()):
                write_debug("Internal Auth Success (IB Mini)")
                self.open_embedded_ib_mini()
            else:
                write_debug("Internal Auth Failed (IB Mini)")
                QMessageBox.warning(self, "경고", "암호가 틀렸습니다.")

    def switch_screen(self, index):
        if get_session_db_host() and index in (0, 3, 4, 5, 7):
            self._deny_remote_local_only("선택한 기능")
            return False
        if index != self.stack.currentIndex() and self._deny_new_work_while_busy():
            return False
        self.stack.setCurrentIndex(index)
        write_debug(f"Switched to Screen Index: {index}")
        self.reset_timer()
        if index == 9:
            self.home_service_timer.start()
            self.refresh_home_firebird_status()
        else:
            self.home_service_timer.stop()
        if index == 1:
            self.setFixedSize(MAIN_WINDOW_WIDTH, 670)
            self.opendate_panel.load_data()
        elif index == 9:
            self.setFixedSize(MAIN_WINDOW_WIDTH, 475)
        elif index == 3:
            self.setFixedSize(MAIN_WINDOW_WIDTH, 700)
            self.firebird_panel.check_status()
        elif index == 0:
            self.setFixedSize(MAIN_WINDOW_WIDTH, 700)
            self.auth_panel.load_current_data()
        elif index == 6:
            self.setFixedSize(MAIN_WINDOW_WIDTH, 700)
            self.simple_payment_panel.load_functions()
        elif index == 7:
            self.setFixedSize(MAIN_WINDOW_WIDTH, 700)
            self.registry_clear_panel.refresh_status()
        elif index == 8:
            width, height = self.admin_tools_panel.recommended_size()
            self.setFixedSize(width, height)
            self.admin_tools_panel.on_show()
        else:
            self.setFixedSize(MAIN_WINDOW_WIDTH, 700)
        return True

    def _deny_new_work_while_busy(self):
        if self.is_critical_operation_running():
            QMessageBox.information(self, "작업 진행 중", "현재 작업이 끝난 뒤 다른 기능을 선택하세요.")
            return True
        return False

    def refresh_home_firebird_status(self):
        if self._thread_is_running(self.home_service_job):
            return
        from mpos_recovery.MposDbRecovery import ServiceJob
        job = ServiceJob(False, self)
        self.home_service_job = job
        job.result.connect(self.update_home_firebird_status)
        job.failed.connect(self.home_firebird_status_failed)
        job.finished.connect(lambda: self.home_firebird_status_finished(job))
        job.start()

    def home_firebird_status_finished(self, job):
        if self.home_service_job is job:
            self.home_service_job = None
        job.deleteLater()
        if self._close_after_home_status:
            self._close_after_home_status = False
            QTimer.singleShot(0, self.close)
        elif self.remaining_seconds <= 0:
            QTimer.singleShot(0, self.close)

    def update_home_firebird_status(self, snapshot):
        from mpos_recovery.service_control import SERVER, GUARDIAN
        services = snapshot["services"]
        processes = snapshot["processes"]
        values = {
            "server": services[SERVER]["state"],
            "guardian": services[GUARDIAN]["state"],
            "fbserver": processes["fbserver.exe"],
            "fbguard": processes["fbguard.exe"],
        }
        for key, value in values.items():
            label = self.home_firebird_labels[key]
            running = value == "RUNNING" if isinstance(value, str) else value
            state = "정상" if running is True else "중지" if running is False else "확인 중"
            color = "#168653" if running is True else "#e00000"
            label.setText(state)
            label.setStyleSheet(f"color:{color}; font-size:12px; font-weight:bold;")

    def home_firebird_status_failed(self, message):
        for label in self.home_firebird_labels.values():
            label.setText("확인 실패")
            label.setStyleSheet("color:#e00000; font-size:12px; font-weight:bold;")
        write_debug(f"Home Firebird status failed: {safe_err_msg(message)}")

    def _thread_is_running(self, thread_obj):
        try:
            return bool(thread_obj and thread_obj.isRunning())
        except Exception:
            return False

    def is_critical_operation_running(self):
        if (self.sales_panel.is_running or self.blank_db_panel.is_deleting or
                self.admin_tools_panel._transaction_running):
            return True
        threads = [
            self.cleanup_panel.worker,
            self.firebird_panel.task_worker,
            self.product_worker,
            self.device_link_worker,
            self.option_update_worker,
            self.recovery_worker,
        ]
        if self.db_recovery_window is not None:
            threads.append(getattr(self.db_recovery_window, "job", None))
        if self.sales_repair_window is not None:
            sales_job = getattr(self.sales_repair_window, "job", None)
            if sales_job is not None and getattr(sales_job, "mode", None) == "repair":
                threads.append(sales_job)
        if self.db_recovery_window is not None:
            service_job = getattr(self.db_recovery_window, "service_job", None)
            if service_job is not None and getattr(service_job, "restart", False):
                threads.append(service_job)
        return any(self._thread_is_running(thread) for thread in threads)

    def stop_timer(self):
        self.auto_close_timer.stop()
        self.btn_recover.setEnabled(False)

    def start_timer(self):
        self.btn_recover.setEnabled(True)
        self.reset_timer()

    def update_timer(self):
        if any(window is not None and window.isVisible()
               for window in (self.db_recovery_window, self.sales_repair_window)):
            self._auto_close_was_busy = True
            self.timer_label.setText("자동 종료: 도구 사용 중")
            return
        if self.is_critical_operation_running():
            self._auto_close_was_busy = True
            self.timer_label.setText("자동 종료: 작업 중")
            return

        if self._auto_close_was_busy:
            self._auto_close_was_busy = False
            self.reset_timer()
            return

        self.remaining_seconds -= 1
        if self.remaining_seconds <= 0:
            self.auto_close_timer.stop()
            self.home_service_timer.stop()
            self.close()
            return

        mins, secs = divmod(self.remaining_seconds, 60)
        self.timer_label.setText(f"자동 종료: {mins:02d}:{secs:02d}")

    def reset_timer(self):
        self.remaining_seconds = 300
        if self.is_critical_operation_running():
            self._auto_close_was_busy = True
            self.timer_label.setText("자동 종료: 작업 중")
        else:
            self.timer_label.setText("자동 종료: 05:00")
        if not self.auto_close_timer.isActive():
            self.auto_close_timer.start(1000)
    def _enable_embedded_ib_quit_guard(self):
        """메인 창이 숨겨진 동안 IB 미니가 닫혀도 QApplication이 종료되지 않게 보호합니다."""
        app = QApplication.instance()
        if app is None:
            return
        if self._ib_previous_quit_on_last_window_closed is None:
            self._ib_previous_quit_on_last_window_closed = app.quitOnLastWindowClosed()
        app.setQuitOnLastWindowClosed(False)
        write_debug("Embedded IB Mini quit guard enabled", force=True)

    def _restore_embedded_ib_quit_guard(self):
        """MetaManager가 다시 표시된 뒤 Qt의 원래 마지막 창 종료 정책을 복원합니다."""
        previous = self._ib_previous_quit_on_last_window_closed
        self._ib_previous_quit_on_last_window_closed = None
        app = QApplication.instance()
        if app is not None and previous is not None:
            app.setQuitOnLastWindowClosed(bool(previous))
        write_debug("Embedded IB Mini quit guard restored", force=True)

    def open_embedded_ib_mini(self):
        """IB 미니를 별도 프로세스나 외부 파일 없이 같은 QApplication에서 엽니다."""
        if self._deny_remote_local_only("IB 미니"):
            return
        if self._deny_new_work_while_busy():
            return
        try:
            if self.ib_mini_window is not None:
                self.ib_mini_window.show()
                self.ib_mini_window.raise_()
                self.ib_mini_window.activateWindow()
                return

            module = load_embedded_ib_module()
            # 별도 실행 때처럼 매번 기본 DB 연결 상태로 시작합니다.
            if hasattr(module, "CURRENT_CUSTOM_DB_PATH"):
                module.CURRENT_CUSTOM_DB_PATH = None

            window = module.IBMiniManager()
            window.setAttribute(Qt.WA_DeleteOnClose, True)
            if hasattr(module, "SCROLLBAR_STYLESHEET"):
                window.setStyleSheet(module.SCROLLBAR_STYLESHEET)
            window.destroyed.connect(self.on_embedded_ib_closed)
            self.ib_mini_window = window

            # MetaManager를 숨기면 IB 미니가 Qt 기준 마지막 보이는 창이 됩니다.
            # 기본 정책(True)에서 그 창을 닫으면 QApplication 전체가 종료되므로,
            # IB 미니가 열려 있는 동안에만 종료 정책을 False로 임시 변경합니다.
            self._enable_embedded_ib_quit_guard()
            self.auto_close_timer.stop()
            self.hide()
            window.show()
            window.raise_()
            window.activateWindow()
            write_debug("Embedded IB Mini opened", force=True)
        except Exception as error:
            self.ib_mini_window = None
            self.show()
            self.raise_()
            self.activateWindow()
            self._restore_embedded_ib_quit_guard()
            self.reset_timer()
            write_debug(
                f"Embedded IB Mini open failed: {safe_err_msg(error)}",
                force=True,
            )
            QMessageBox.critical(
                self,
                "IB 미니 실행 오류",
                "내장 IB 미니를 실행하지 못했습니다.\n\n"
                + safe_err_msg(error),
            )

    def on_embedded_ib_closed(self, *args):
        self.ib_mini_window = None
        # MetaManager를 먼저 다시 표시한 뒤 원래 종료 정책을 복원해야 합니다.
        self.show()
        self.raise_()
        self.activateWindow()
        self._restore_embedded_ib_quit_guard()
        self.reset_timer()
        write_debug("Embedded IB Mini closed - MetaManager restored", force=True)

    def run_disk_cleanup(self): self.switch_screen(2)
    def run_product_cleanup(self):
        if self._deny_new_work_while_busy():
            return
        if self.product_worker and self.product_worker.isRunning():
            QMessageBox.information(self, "알림", "상품코드 정리가 이미 진행 중입니다.")
            return

        reply = QMessageBox.question(
            self,
            "상품코드 정리",
            "PI_MASTER 상품과 PI_1 대분류의 중복된 SEQ값을 분리합니다.\n"
            "두 테이블은 한 트랜잭션으로 처리됩니다.\n"
            "주의: 상품 및 대분류의 키맵 순서가 바뀔 수 있습니다.\n\n"
            "계속 진행하시겠습니까?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.btn_product_fix.setEnabled(False)
            self.product_worker = ProductCleanupWorker()
            self.product_worker.log_signal.connect(self.auth_panel.log_msg)
            self.product_worker.finished_signal.connect(self.on_product_cleanup_finished)
            self.product_worker.start()

    def on_product_cleanup_finished(self, message, message_type):
        self.btn_product_fix.setEnabled(True)
        self.reset_timer()
        if message_type == "SUCCESS":
            QMessageBox.information(self, "완료", message)
        else:
            QMessageBox.critical(self, "오류", message)
    def run_device_link_recovery(self):
        if self._deny_new_work_while_busy():
            return
        if self.device_link_worker and self.device_link_worker.isRunning():
            QMessageBox.information(self, "알림", "상품별인쇄설정 누락복구가 이미 진행 중입니다.")
            return

        reply = QMessageBox.question(
            self,
            "상품별인쇄설정 누락복구",
            "PI_MASTER에는 있지만 SS_DEVICE_LINK에 없는 상품을 생성하고,\n"
            "중복된 상품별 인쇄설정을 1건으로 정리합니다.\n\n"
            "계속 진행하시겠습니까?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return

        self.stop_timer()
        self.btn_device_link_recovery.setEnabled(False)
        self.device_link_worker = DeviceLinkRecoveryWorker()
        self.device_link_worker.finished_signal.connect(self.on_device_link_recovery_finished)
        self.device_link_worker.start()

    def on_device_link_recovery_finished(self, message, message_type):
        self.start_timer()
        self.btn_device_link_recovery.setEnabled(True)

        if message_type == "SUCCESS":
            QMessageBox.information(self, "완료", message)
        else:
            QMessageBox.critical(self, "오류", message)

    def find_script_path(self):
        base_dir = get_base_path()
        target = os.path.join(base_dir, "SS_OPTION.txt")
        if os.path.exists(target):
            return target
        fallback = get_resource_path("SS_OPTION.txt")
        if os.path.exists(fallback):
            return fallback
        return None

    def run_option_recovery(self):
        if self._deny_new_work_while_busy():
            return
        if self._thread_is_running(self.option_update_worker) or self._thread_is_running(self.recovery_worker):
            QMessageBox.information(self, "알림", "옵션설정 확인 또는 옵션 복구가 이미 진행 중입니다.")
            return

        reply = QMessageBox.question(
            self,
            "옵션 복구",
            "옵션코드 초기화 후 기존 일부 설정값은 다시 반영됩니다.\n"
            "만약 백화현상이 난다면 메인 화면의 선후불 변경을 사용하세요.\n\n"
            "계속 진행하시겠습니까?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            return

        self.stop_timer()
        self.option_update_status = ""
        self.option_update_message = ""
        local_path = os.path.join(get_base_path(), "SS_OPTION.txt")
        fallback_path = get_resource_path("SS_OPTION.txt")
        self.option_update_worker = OptionFileUpdateWorker(
            SS_OPTION_UPDATE_URL,
            local_path,
            fallback_path,
        )
        self.option_update_worker.log_signal.connect(self.auth_panel.log_msg)
        self.option_update_worker.finished_signal.connect(self.on_option_file_checked)
        self.option_update_worker.start()

    def on_option_file_checked(self, status, lines, message, details):
        self.option_update_status = status
        self.option_update_message = message

        if status == "ERROR":
            self.start_timer()
            QMessageBox.critical(self, "옵션설정 오류", message)
            return

        if status == "OFFLINE":
            reply = QMessageBox.warning(
                self,
                "온라인 확인 실패",
                f"{message}\n\n"
                "온라인 비교 없이 기존 옵션설정으로 복구를 계속 진행하시겠습니까?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if reply != QMessageBox.Yes:
                self.start_timer()
                return

        if status in ("UPDATE_AVAILABLE", "CREATE_AVAILABLE"):
            remote_count = int(details.get("remote_count", 0)) if isinstance(details, dict) else 0
            QMessageBox.information(
                self,
                "옵션 업데이트",
                "옵션 업데이트가 발견되었습니다.\n"
                "업데이트 후 진행합니다.",
                QMessageBox.Ok,
            )

            try:
                if not isinstance(details, dict):
                    raise ValueError("온라인 옵션설정 정보가 올바르지 않습니다.")
                remote_data = details.get("remote_data")
                local_path = str(
                    details.get("local_path")
                    or os.path.join(get_base_path(), "SS_OPTION.txt")
                )
                if not isinstance(remote_data, (bytes, bytearray)) or not remote_data:
                    raise ValueError("다운로드한 온라인 옵션설정이 없습니다.")

                existed_before = os.path.isfile(local_path)
                backup_path = replace_ss_option_file_atomic(local_path, bytes(remote_data))
                saved = load_valid_ss_option_file(local_path)
                if not saved:
                    raise ValueError("온라인 옵션설정 교체 후 재검증에 실패했습니다.")

                lines = saved[0]
                if existed_before:
                    status = "UPDATED"
                    message = (
                        f"온라인 변경사항을 반영해 옵션설정을 업데이트했습니다. "
                        f"({remote_count}개 SQL, 기존 파일 백업 완료)"
                    )
                else:
                    status = "CREATED"
                    message = f"온라인 옵션설정을 새로 저장했습니다. ({remote_count}개 SQL)"

                self.option_update_status = status
                self.option_update_message = message
                details["backup_path"] = backup_path
                self.auth_panel.log_msg(message)
            except Exception as error:
                self.start_timer()
                QMessageBox.critical(
                    self,
                    "옵션 업데이트 실패",
                    "옵션설정을 업데이트하지 못해 옵션 복구를 중단합니다.\n\n"
                    + option_setting_display_error(error),
                )
                return

        # SAME은 별도 안내창 없이 바로 진행합니다.
        if not lines:
            self.start_timer()
            QMessageBox.critical(self, "옵션설정 오류", "적용할 옵션설정 내용이 없습니다.")
            return

        self.recovery_worker = OptionRecoveryWorker(lines)
        self.recovery_worker.log_signal.connect(self.auth_panel.log_msg)
        self.recovery_worker.finished_signal.connect(self.on_recovery_finished)
        self.recovery_worker.start()

    def on_recovery_finished(self, result):
        self.start_timer()
        if result == "SUCCESS":
            status_messages = {
                "UPDATED": "온라인 변경사항을 반영해 옵션설정을 업데이트한 후 적용했습니다.",
                "CREATED": "온라인 옵션설정을 새로 저장한 후 적용했습니다.",
                "SAME": "온라인 파일과 동일하여 현재 옵션설정에 그대로 적용했습니다.",
                "OFFLINE": "온라인 확인에는 실패했지만 사용자가 선택한 기존 옵션설정을 적용했습니다.",
            }
            update_result = status_messages.get(self.option_update_status, self.option_update_message)
            QMessageBox.information(
                self,
                "완료",
                "옵션 복구가 성공적으로 완료되었습니다.\n\n" + update_result,
            )
        elif result.startswith("FAIL:"):
            QMessageBox.critical(self, "오류", f"복구 실패:\n{result[5:]}")
    def closeEvent(self, event):
        if self.is_critical_operation_running():
            QMessageBox.warning(
                self,
                "작업 진행 중",
                "현재 DB 또는 시스템 작업이 진행 중이므로 종료할 수 없습니다.\n작업 완료 후 다시 종료하세요."
            )
            event.ignore()
            return

        recovery_status_job = None
        if self.db_recovery_window is not None:
            recovery_status_job = getattr(self.db_recovery_window, "service_job", None)
        sales_read_job = None
        if self.sales_repair_window is not None:
            sales_read_job = getattr(self.sales_repair_window, "job", None)
        if (self._thread_is_running(self.home_service_job) or
                self._thread_is_running(self.firebird_panel.monitor_worker) or
                self._thread_is_running(recovery_status_job) or
                self._thread_is_running(sales_read_job)):
            self.home_service_timer.stop()
            self.firebird_panel.timer_check.stop()
            if self.db_recovery_window is not None:
                self.db_recovery_window.service_timer.stop()
            self._close_after_home_status = True
            event.ignore()
            QTimer.singleShot(300, self.close)
            return
        self._close_after_home_status = False

        try:
            self.auto_close_timer.stop()
            self.title_timer.stop()
            self.firebird_panel.timer_check.stop()
            self.home_service_timer.stop()
        except Exception:
            pass

        for window in (self.db_recovery_window, self.sales_repair_window):
            if window is not None:
                window.close()

        try:
            if self.ping_worker and self.ping_worker.isRunning():
                self.ping_worker.requestInterruption()
                if not self.ping_worker.wait(3000):
                    event.ignore()
                    QTimer.singleShot(300, self.close)
                    return
        except Exception:
            pass

        event.accept()

if __name__ == "__main__":
    # [Added for EXE Loop Fix]
    # 스크립트 실행용으로 호출된 경우, 메인 GUI를 띄우지 않고 해당 스크립트만 실행
    if len(sys.argv) >= 3 and sys.argv[1] == "--execute-script":
        script_path = sys.argv[2]
        # sys.argv 정리 (스크립트가 자신의 인자를 제대로 인식하도록)
        sys.argv = [script_path] + sys.argv[3:]
        try:
            import runpy
            # 스크립트가 있는 디렉토리를 sys.path에 추가 (모듈 import 문제 방지)
            sys.path.insert(0, os.path.dirname(script_path))
            runpy.run_path(script_path, run_name="__main__")
        except Exception as e:
            ctypes.windll.user32.MessageBoxW(0, f"스크립트 실행 중 오류가 발생했습니다:\n{e}", "실행 오류", 0x10)
        sys.exit(0)

    if not run_as_admin():
        sys.exit(1)
    app = QApplication(sys.argv)
    app_icon_path = get_resource_path("MetaManager.ico")
    if os.path.exists(app_icon_path):
        app.setWindowIcon(QIcon(app_icon_path))
    app.setStyle("Fusion")
    apply_dialog_theme(app)
    while True:
        pwd_dlg = PasswordDialog()
        if pwd_dlg.exec_() == QDialog.Accepted:
            if is_login_password(pwd_dlg.get_pw()): 
                write_debug("Initial Login Success", force=True)
                break 
            else: 
                write_debug("Initial Login Failed")
                QMessageBox.warning(None, "경고", "암호가 틀렸습니다. 다시 입력해주세요.")
        else: sys.exit(0)
    win = MetaManagerWindow(); win.show(); sys.exit(app.exec_())
