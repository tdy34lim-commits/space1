"""서울시 행정동별 출동 건수 Choropleth 지도."""

from __future__ import annotations

import json
import re
from pathlib import Path

import plotly.express as px
import streamlit as st


DATA_PATH = Path(__file__).parent / "data" / "dong_emergency_count.geojson"
SEOUL_CITY_HALL = {"lat": 37.5665, "lon": 126.9780}


def find_property(properties: dict, candidates: tuple[str, ...]) -> str | None:
    """대소문자, 공백, 밑줄 차이를 무시하고 GeoJSON 속성 키를 찾는다."""
    normalized = {
        "".join(char for char in key.lower() if char.isalnum()): key
        for key in properties
    }
    for candidate in candidates:
        key = normalized.get("".join(char for char in candidate.lower() if char.isalnum()))
        if key:
            return key
    return None


@st.cache_data
def load_geojson(path: Path) -> tuple[dict, str, str, str]:
    with path.open(encoding="utf-8") as file:
        geojson = json.load(file)

    if not geojson.get("features"):
        raise ValueError("GeoJSON에 features가 없습니다.")

    properties = geojson["features"][0].get("properties", {})
    code_key = find_property(
        properties,
        ("adm_cd", "admcode", "dong_code", "dongcode", "code", "행정동코드", "행정동 코드"),
    )
    name_key = find_property(
        properties,
        ("adm_nm", "admname", "dong_name", "dongname", "name", "행정동명", "행정동 이름"),
    )
    count_key = find_property(
        properties,
        ("emergency_count", "emergencycount", "dispatch_count", "dispatchcount", "count", "출동건수", "출동 건수"),
    )

    if not all((code_key, name_key, count_key)):
        raise ValueError(
            "필수 속성(행정동 코드, 행정동 이름, 출동 건수)을 찾지 못했습니다. "
            f"현재 속성: {', '.join(properties)}"
        )
    return geojson, code_key, name_key, count_key


def is_mokdong(feature: dict, name_key: str) -> bool:
    """목1동, 목2동 등 양천구 목동 행정동만 판별한다."""
    dong_name = str(feature.get("properties", {}).get(name_key, ""))
    return bool(re.fullmatch(r"목\d+동", dong_name))


def main() -> None:
    st.set_page_config(page_title="서울시 행정동별 출동 건수", layout="wide")
    st.title("서울시 행정동별 출동 건수")
    st.caption("색이 진한 빨간색일수록 출동 건수가 많습니다.")

    if not DATA_PATH.exists():
        st.error("data/dong_emergency_count.geojson 파일을 찾을 수 없습니다.")
        st.info("GitHub 저장소의 data 폴더에 GeoJSON 파일을 추가해 주세요.")
        return

    try:
        geojson, code_key, name_key, count_key = load_geojson(DATA_PATH)
    except (OSError, json.JSONDecodeError, ValueError) as error:
        st.error(f"데이터를 불러올 수 없습니다: {error}")
        return

    only_mokdong = st.toggle("목동만 보이기", value=False)
    visible_features = geojson["features"]
    if only_mokdong:
        visible_features = [
            feature for feature in geojson["features"] if is_mokdong(feature, name_key)
        ]
        if not visible_features:
            st.warning("이 데이터에서 목1동, 목2동 등의 행정동을 찾지 못했습니다.")
            return

    visible_geojson = {**geojson, "features": visible_features}
    feature_ids = [str(feature["properties"][code_key]) for feature in visible_features]
    counts = [float(feature["properties"][count_key]) for feature in visible_features]
    names = [str(feature["properties"][name_key]) for feature in visible_features]

    figure = px.choropleth_map(
        locations=feature_ids,
        geojson=visible_geojson,
        featureidkey=f"properties.{code_key}",
        color=counts,
        color_continuous_scale=[(0, "#ffffff"), (1, "#e31a1c")],
        range_color=(min(counts), max(counts)),
        custom_data=[names, feature_ids, counts],
        map_style="carto-positron",
        center=SEOUL_CITY_HALL,
        zoom=10.4 if not only_mokdong else 12.3,
        opacity=0.72,
        labels={"color": "출동 건수"},
    )
    figure.update_traces(
        marker_line_width=0.6,
        marker_line_color="#666666",
        hovertemplate=(
            "<b>%{customdata[0]}</b><br>"
            "행정동 코드: %{customdata[1]}<br>"
            "출동 건수: %{customdata[2]:,.0f}<extra></extra>"
        ),
    )
    figure.update_layout(
        margin={"r": 0, "t": 0, "l": 0, "b": 0},
        coloraxis_colorbar={"title": "출동 건수"},
    )
    st.plotly_chart(figure, use_container_width=True)


if __name__ == "__main__":
    main()
