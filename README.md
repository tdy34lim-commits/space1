# 서울시 행정동별 출동 건수 지도

Plotly choropleth map과 Streamlit으로 서울시 행정동별 출동 건수를 시각화합니다.

## 실행

1. `dong_emergency_count.geojson` 파일을 `data/dong_emergency_count.geojson`로 복사합니다.
2. 의존성을 설치합니다: `pip install -r requirements.txt`
3. 앱을 실행합니다: `streamlit run app.py`

마우스를 행정동에 올리면 행정동 이름, 행정동 코드, 출동 건수가 표시됩니다. 처음에는 서울시청을 중심으로 보이며, `목동만 보기` 토글로 목동 행정동만 필터링할 수 있습니다.

## Streamlit Community Cloud 배포

GitHub 저장소에 이 폴더와 `data/dong_emergency_count.geojson`을 커밋·푸시한 뒤, Streamlit Community Cloud에서 저장소를 선택하고 메인 파일을 `app.py`로 지정하세요.
