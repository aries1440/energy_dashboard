# ⚡ 에너지 섹터 투자 정보 & AI 분석 게시판

매일 한국 시간 오전 7시에 미국 에너지정보청(EIA) 데이터를 자동으로 수집하고, Gemini AI가 분석한 브리핑과 그래프를 띄워주는 자동화 대시보드입니다.

## 설치 및 배포 순서
1. GitHub 새 저장소(Private 권장)에 이 폴더의 모든 파일을 업로드합니다.
2. 저장소 `Settings` → `Secrets and variables` → `Actions` → `New repository secret`에서 아래 2개 키를 등록합니다.
   - `EIA_API_KEY`
   - `GEMINI_API_KEY`
3. 저장소 상단 `Actions` 탭 → `Daily EIA Energy Update` → `Run workflow`를 눌러 첫 데이터를 생성합니다.
4. https://share.streamlit.io 에서 GitHub 로그인 후 `Create app` → 해당 저장소와 `app.py`를 선택해 배포합니다.
