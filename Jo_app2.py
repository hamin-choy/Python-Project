# -*- coding: utf-8 -*-
"""
Created on Mon Nov  2 15:46:26 2026

@author: letuin
"""
# run-->configuration per file  --> 
# Runner : external terminal
# following  directory  :  ......pyworkspace

# %%

import streamlit as st
import sys
from streamlit.web import cli as stcli
import Jo_project_python as pj2
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.graph_objects as go 
# pip install plotly

import matplotlib.font_manager as fm
import platform
import os

# OS별 한글 폰트 자동 설정
system_name = platform.system()

if system_name == 'Windows':
    plt.rc('font', family='Malgun Gothic')
elif system_name == 'Darwin':  # macOS
    plt.rc('font', family='AppleGothic')
else:  # Linux (Streamlit Cloud 등)
    font_path = "/usr/share/fonts/truetype/nanum/NanumGothic.ttf"
    if os.path.exists(font_path):
        fm.fontManager.addfont(font_path)
    font_name = fm.FontProperties(fname=font_path).get_name()
    plt.rcParams["font.family"] = font_name
    plt.rc('font', family='NanumGothic')

# 마이너스 기호 깨짐 방지
plt.rcParams['axes.unicode_minus'] = False


# 공통 Plotly 그래프 글씨 크기
def apply_plotly_style(fig):
    fig.update_layout(
        font=dict(size=10, family="Malgun Gothic, NanumGothic, Noto Sans KR, Arial, sans-serif"),
        title_font_size=15, legend_font_size=10,
    )
    fig.update_xaxes(title_font_size=12, tickfont_size=10)
    fig.update_yaxes(title_font_size=12, tickfont_size=10)
    fig.update_coloraxes(colorbar=dict(tickfont=dict(size=10), title=dict(font=dict(size=12))))
    return fig



# 공통 화면 스타일
st.set_page_config(page_title='Project2: 공정 데이터 분석', layout='wide')
st.markdown("""<style>
h1 {font-size: 28px !important;}
h2 {font-size: 24px !important;}
h3 {font-size: 20px !important;}
.stMarkdown p {font-size: 16px;}
[data-testid="stCaptionContainer"] p {font-size: 14px;}
</style>""", unsafe_allow_html=True)

@st.cache_data
def get_all_dataset():
    
    with st.spinner("데이터 세트를 구성 중입니다..."):
        
        df_pecvd, df_waf, df_recipe=pj2.load_data()
        print('ok')
        
    return df_pecvd, df_waf, df_recipe

df_pecvd, df_waf, df_recipe=get_all_dataset()






# 1. 페이지 설정



# ==============================================================================
# [메뉴 순서 수정]
# ==============================================================================
def main() :
    menus = [
        "1. 탐색적 데이터 분석 (EDA)",
        "2. 웨이퍼 좌표",
        "3. 웨이퍼 두께 분포 (Heatmap)",
        "4. 분산분석(ANOVA)",
        "5. 설정값 추종 성능 분석",
        "6. 레시피 상관 분석",
        "7. 최소제곱법 (OLS)",
        "8. 시계열 자료",
        "9. 최적 레시피 도출",
        "10. 저증착 영역 방향성 분석",
    ]
    menu = st.sidebar.radio("Project2: 공정 데이터 분석", menus)
    if menu != menus[8]:
        st.title(menu)

    if menu == menus[0]:
        # [v11] EDA: 데이터 탐색 및 기초통계량
        datasets = {'df_pecvd': df_pecvd, 'df_waf': df_waf,
                    'df_recipe': df_recipe}
        selected = st.radio('데이터를 선택하세요:', list(datasets),
                            horizontal=True, key='eda_dataset')
        df_selected = datasets[selected]
        st.caption(f'{selected} | {df_selected.shape[0]} Rows × '
                   f'{df_selected.shape[1]} Columns')

        keyword = st.text_input('컬럼 검색 (대소문자 구분 없음)',
                                placeholder='예: setpoint, Pressure, Temp',
                                key='eda_keyword').strip().casefold()
        cols = [c for c in df_selected.columns if keyword in str(c).casefold()]
        df_view = df_selected.loc[:, cols]
        tab_overview, tab_stats = st.tabs(['데이터 탐색', '기초통계량'])

        with tab_overview:
            sort_by = st.radio('정렬 기준', ['고유값 개수', '기존 순서', '컬럼 이름'],
                               horizontal=True, key='eda_sort')
            overview = pj2.eda_overview_pro(df_view)
            if sort_by == '고유값 개수':
                overview = overview.sort_values('Unique Count', kind='stable')
            elif sort_by == '컬럼 이름':
                overview = overview.sort_values('Column', key=lambda s: s.str.casefold(),
                                                kind='stable')
            st.dataframe(overview.reset_index(drop=True), use_container_width=True,
                         hide_index=True)
            

        with tab_stats:
            stats_df = pj2.eda_statistics_pro(df_view)
            if stats_df.empty:
                st.caption('선택한 컬럼에 수치형 데이터가 없습니다.')
            else:
                st.dataframe(stats_df.style.format(pj2.eda_format_value,
                             subset=['Mean', 'Std', 'Min', 'Median', 'Max'],
                             na_rep='-'), use_container_width=True, hide_index=True)
        
    # ==========================================================================
    # [추가 1] 2. 웨이퍼 좌표 (Run#1 기준 49포인트 좌표 및 두께 표시)
    # ==========================================================================
    elif menu == menus[1]:
        fig = pj2.wafer_coord_pro(df_waf, 'Run#1')
        st.pyplot(fig)
        plt.close(fig)
    # ==========================================================================
    
    # ==========================================================================
    # [추가 2] 5. 웨이퍼 Heatmap 메뉴 UI 및 실행 로직 추가
    # ==========================================================================
    elif menu == menus[2]:
        
        wafer_list = df_waf.columns[3:].tolist()
        selected_wafers = st.multiselect(
            "웨이퍼를 선택하세요: 선택 내용이 없을시에는 모두 프린트 합니다",
            options=wafer_list,
            default=wafer_list
        )
        
        fix_scale = st.radio(
            "Thickness value(컬러 스케일) 고정 :",
            [True, False],
            horizontal=True,
            index=0
        )
        
        if st.button("함수 실행"):
            with st.spinner("웨이퍼 히트맵을 생성 중입니다..."):
                fig = pj2.wafer_heatmap_pro(df_waf, selected_wafers, fix_scale)
                st.pyplot(fig)
                plt.close(fig)
    # ==========================================================================
    
    elif menu == menus[3]:
        # [v12] 전체 두께 분포: Target과 독립적으로 표시
        st.subheader('Wafer Thickness Distribution')
        wafers = df_waf.columns[3:].tolist()
        if not wafers:
            st.warning('웨이퍼 두께 데이터가 없습니다.')
            return
        fig = pj2.anova_boxplot_pro(df_waf)
        st.pyplot(fig)
        plt.close(fig)

        st.divider()
        st.subheader('ANOVA Analysis')
        st.write('기준 웨이퍼와 각 웨이퍼 간 두께 평균 차이가 통계적으로 유의한지 평가합니다.')
        left, right = st.columns(2)
        with left:
            target = st.selectbox('기준 웨이퍼 (Target)', wafers,
                                  index=wafers.index('Prerun1') if 'Prerun1' in wafers else 0)
        with right:
            alpha = st.radio('유의수준 (α)', [0.01, 0.05, 0.10],
                             index=1, horizontal=True, format_func=lambda v: f'{v:.2f}')
        result = pj2.anova_pro(df_waf, target, alpha)
        if result.empty:
            st.warning('비교할 웨이퍼가 없습니다.')
            return
        fig = pj2.anova_result_plot(result, target, alpha)
        st.pyplot(fig)
        plt.close(fig)

        st.subheader('Statistical Analysis Result')
        result = result.copy()
        result['검정 결과'] = result['p-value'].map(
            lambda p: '검정 불가' if not pj2.np.isfinite(p) else
            ('기각' if p < alpha else '기각 못함'))
        def color_result(v):
            return 'color: #d9534f' if v == '기각' else ('color: #3679bf' if v == '기각 못함' else '')
        st.dataframe(result.reset_index().style.format({
            'Mean (Å)': '{:.2f}', 'ΔThickness (Å)': '{:+.2f}',
            'F-value': '{:.2f}', 'F-critical': '{:.2f}',
            'df1': '{:.0f}', 'df2': '{:.0f}',
            'p-value': lambda v: f'{v:.2E}' if v < 0.001 else f'{v:.4f}'
        }, na_rep='-').map(color_result, subset=['검정 결과']),
            use_container_width=True, hide_index=True)
        st.caption('F-critical: 유의수준과 자유도에 따라 계산되는 F 임계값입니다. '
                   'df1 = 집단 간 자유도, df2 = 집단 내 자유도입니다.')
        st.caption('ΔThickness = 비교 웨이퍼 평균 두께 − 기준 웨이퍼 평균 두께 (Å). '
                   '양수는 증가, 음수는 감소를 의미합니다.')
                
    elif menu == menus[4]:
        st.write("각 Run에서 레시피 설정값과 같은 시점의 FDC 실측값을 비교합니다.")
        timed = pj2.timeseries_data(df_pecvd, df_recipe)
        left, right, last = st.columns([2, 1, 1])
        param = left.selectbox("그래프 항목", pj2.TS_PARAMS, key="track_param")
        start = right.number_input("시작부 제외 (초)", min_value=0, value=0, key="track_start")
        end = last.number_input("종료부 제외 (초)", min_value=0, value=0, key="track_end")
        runs = st.multiselect("Run 선택 (비우면 전체)", pj2.timeseries_wafer_list(timed),
                              key="track_runs")
        duration = timed.groupby("Run")["Elapsed"].transform("max")
        keep = (timed["Elapsed"] >= start) & (timed["Elapsed"] <= duration - end)
        if runs:
            keep &= timed["Run"].isin(runs)
        window = timed.loc[keep]
        if window.empty:
            st.warning("분석할 데이터가 없습니다. 제외 시간을 줄여 주세요.")
            return
        omitted = len(runs or timed["Run"].unique().tolist()) - window["Run"].nunique()
        if omitted:
            st.warning(f"시간 범위에 측정값이 없는 Run {omitted}개를 제외했습니다.")
        summary = pj2.tracking_pro(window)
        if summary.empty:
            st.warning("유효한 설정값과 실측값 쌍이 없습니다.")
            return
        st.caption("기본 범위는 기존 전처리를 거친 Depo 전체입니다. 각 Run의 첫 측정과 마지막 측정을 기준으로 제외 시간을 적용합니다. "
                   "한 Run에서 설정값이 바뀌면 설정값별로 나누어 집계합니다.")
        view = summary.loc[summary["Parameter"] == param].copy()
        unit = pj2.TS_UNITS[param]
        if not view.empty:
            if (view["N"] == 1).any():
                st.info("측정값이 1개인 설정값이 있습니다. 표에서 N을 확인하고 8번 시계열 메뉴에서 전환 시점인지 확인하세요.")
            view["label"] = "Run#" + view["WaferNo"]
            repeated = view["label"].duplicated(keep=False)
            view.loc[repeated, "label"] += " · " + view.loc[repeated, "Target"].astype(str)
            a, b = st.columns(2)
            fig = go.Figure()
            for name, title, color, symbol in [
                ("Target", "설정값", "#0f766e", "diamond-open"),
                ("Mean", "실측 평균", "#2563eb", "circle")]:
                fig.add_scatter(x=view["label"].tolist(), y=view[name].tolist(),
                                name=title, mode="markers",
                                marker=dict(color=color, symbol=symbol,
                                            size=13 if name == "Target" else 7),
                                hovertemplate="%{x}<br>%{y:.4f}<extra>"+title+"</extra>")
            fig.update_layout(title=f"{param} 설정값과 실측 평균", yaxis_title=unit,
                              legend=dict(orientation="h", y=1.13), height=370,
                              margin=dict(t=100, b=85, l=45, r=15))
            fig.update_xaxes(type="category", tickangle=-50)
            a.plotly_chart(apply_plotly_style(fig), use_container_width=True)
            relative = view["Error (%)"].notna().all()
            metric = "Error (%)" if relative else "Bias"
            fig = go.Figure(go.Bar(x=view["label"].tolist(), y=view[metric].tolist(),
                            marker_color=["#c05a22" if v > 0 else "#167e85" for v in view[metric]],
                            hovertemplate="%{x}<br>%{y:+.4f}<extra></extra>"))
            fig.update_layout(title=f"{param} 설정값 대비 평균 편차",
                              yaxis_title="상대오차 (%)" if relative else f"Bias ({unit})",
                              height=370, margin=dict(t=100, b=85, l=45, r=15))
            fig.update_xaxes(type="category", tickangle=-50)
            fig.update_yaxes(zeroline=True, zerolinecolor="#65748b")
            b.plotly_chart(apply_plotly_style(fig), use_container_width=True)
        else:
            st.info("선택한 항목에 유효한 측정값이 없습니다.")
        st.subheader("Run별 추종 성능")
        only = st.checkbox("표와 CSV에 그래프 항목만 표시", key="track_only")
        table = view[summary.columns] if only else summary
        st.caption("Bias = 실측 평균 − 설정값  |  Error (%) = Bias ÷ 설정값 × 100  |  "
                   "RMSE = 각 시점 오차의 제곱 평균에 제곱근을 취한 값  |  N = 유효 측정 쌍 수")
        st.caption("양수는 설정값 초과, 음수는 미달입니다. 온도(°C)와 설정값 0은 상대오차를 표시하지 않습니다. "
                   "Bias와 RMSE의 단위는 Unit 열과 같습니다.")
        st.dataframe(table.style.format({"Target":"{:g}", "Mean":"{:.4f}",
                     "Bias":"{:+.4f}", "Error (%)":"{:+.4f}", "RMSE":"{:.4f}"},
                     na_rep="—"), hide_index=True, use_container_width=True)
        st.download_button("분석 결과 CSV 다운로드", table.to_csv(index=False).encode("utf-8-sig"),
                           file_name="tracking_results.csv", mime="text/csv")

    # [추가] 6. 레시피 상관계수
    elif menu == menus[5]:

        st.markdown("## PECVD Recipe Correlation Analysis")

        # 분석 옵션
        col1, col2, col3 = st.columns(3)

        with col1:
            mode = st.radio(
                'Parameter Type',
                ['recipe', 'flow'],
                horizontal=True
            )

        with col2:
            method = st.radio(
                'Correlation Method',
                ['pearson', 'spearman'],
                horizontal=True
            )

        with col3:
            target = st.selectbox(
                'Target',
                ['waf_mean', 'waf_uniformity']
            )

        # 데이터 분석
        df_corr, corr_matrix, df_rank = (
            pj2.correlation_pro(
                df_recipe,
                mode,
                method
            )
        )

        df_target = df_rank[
            df_rank['Target'] == target
        ]

        valid_rank = df_target.dropna(subset=['Correlation'])
        if valid_rank.empty:
            st.warning('유효한 상관계수를 계산할 수 없습니다.')
            return
        best = valid_rank.iloc[0]

        # KPI 표시
        k1, k2, k3, k4 = st.columns(4)

        k1.metric(
            'Wafer Count',
            len(df_corr)
        )

        k2.metric(
            'Key Parameter',
            best['Parameter']
        )

        k3.metric(
            'Correlation',
            f"{best['Correlation']:.3f}"
        )

        k4.metric(
            'p-value',
            f"{best['p-value']:.5f}"
        )

        st.divider()

        # 분석 그래프 영역
        left, right = st.columns([1.2, 1])

        # 1. Correlation Heatmap
        with left:

            st.subheader('Correlation Matrix')

            fig_heat = px.imshow(
                corr_matrix,
                text_auto='.2f',
                color_continuous_scale='RdBu_r',
                zmin=-1,
                zmax=1,
                aspect='equal'
            )

            fig_heat.update_layout(
                height=550,
                coloraxis_colorbar=dict(
                    title='Correlation'
                ),
                margin=dict(
                    l=20, r=20, t=20, b=20
                )
            )

            apply_plotly_style(fig_heat)

            st.plotly_chart(

                fig_heat,
                use_container_width=True
            )

        # 2. Correlation Ranking
        with right:

            st.subheader('Parameter Ranking')

            df_bar = df_target.sort_values(
                'Abs_Correlation'
            )

            colors = [
                '#D9534F' if r >= 0 else '#3679BF'
                for r in df_bar['Correlation']
            ]

            fig_bar = go.Figure(
                go.Bar(
                    x=df_bar['Correlation'],
                    y=df_bar['Parameter'],
                    orientation='h',
                    marker_color=colors,
                    text=df_bar['Correlation'].round(3),
                    textposition='outside',
                    customdata=df_bar[['p-value']],
                    hovertemplate=(
                        'Parameter: %{y}<br>'
                        'Correlation: %{x:.3f}<br>'
                        'p-value: %{customdata[0]:.5f}'
                        '<extra></extra>'
                    )
                )
            )

            fig_bar.add_vline(
                x=0,
                line_color='gray'
            )

            fig_bar.update_layout(
                height=550,
                xaxis=dict(
                    range=[-1.15, 1.15],
                    title='Correlation Coefficient'
                ),
                yaxis_title='',
                margin=dict(
                    l=20, r=20, t=20, b=20
                )
            )

            apply_plotly_style(fig_bar)

            st.plotly_chart(

                fig_bar,
                use_container_width=True
            )

        st.divider()

        # 3. Scatter Plot & Regression Analysis

        st.subheader('Parameter Regression Analysis')
        
        parameter = st.selectbox(
            'Parameter 선택',
            df_target['Parameter'].tolist()
        )
        
        # 분석 데이터 복사 및 결측치 제거
        df_plot = df_corr[
            ['WaferNo', parameter, target]
        ].dropna().copy()
        
        # 마우스 오버용 실제 데이터 보존
        df_plot['Original_X'] = df_plot[parameter]
        df_plot['Original_Y'] = df_plot[target]
        
        
        # 1. Pearson / Spearman 분석 방식 선택
        if method == 'pearson':
        
            x_label = parameter
            y_label = target
        
            graph_title = 'Pearson - Linear Regression'
            r2_label = 'R²'
            desc_label = '설명력'
        
        else:
        
            # 실제 데이터를 순위로 변환
            df_plot[parameter] = df_plot[parameter].rank(
                method='average'
            )
        
            df_plot[target] = df_plot[target].rank(
                method='average'
            )
        
            x_label = parameter + ' (Rank)'
            y_label = target + ' (Rank)'
        
            graph_title = 'Spearman - Rank Regression'
            r2_label = 'Rank R²'
            desc_label = '순위 설명력'
        
        
        # 2. 회귀분석 가능 여부 확인
        if (
            len(df_plot) < 3
            or df_plot[parameter].nunique() < 2
            or df_plot[target].nunique() < 2
        ):
        
            st.warning('회귀분석에 필요한 데이터가 부족합니다.')
        
        else:
        
            # 3. Scatter Plot 및 회귀선 생성
            fig_scatter = px.scatter(
                df_plot,
                x=parameter,
                y=target,
                hover_name='WaferNo',
                hover_data={
                    'Original_X': ':.4f',
                    'Original_Y': ':.4f'
                },
                trendline='ols',
                trendline_color_override='#E45756',
                labels={
                    parameter: x_label,
                    target: y_label,
                    'Original_X': '실제 설정/측정값',
                    'Original_Y': '실제 Wafer 결과값'
                },
                title=graph_title
            )


            # 4. OLS 회귀분석 결과 추출
            results = px.get_trendline_results(fig_scatter)

            model = results.iloc[0]['px_fit_results']


            # 5. 회귀분석 결과 계산
            r2 = float(model.rsquared)

            intercept = float(model.params.iloc[0] if hasattr(model.params, "iloc") else model.params[0])
            slope = float(model.params.iloc[1] if hasattr(model.params, "iloc") else model.params[1])

            p_value = float(model.pvalues.iloc[1] if hasattr(model.pvalues, "iloc") else model.pvalues[1])

            n = int(model.nobs)


            # 6. 상관계수 계산 결과 가져오기
            selected = df_target[
                df_target['Parameter'] == parameter
            ].iloc[0]

            correlation = selected['Correlation']
            corr_p_value = selected['p-value']

            corr_label = (
                'Pearson (r)'
                if method == 'pearson'
                else 'Spearman (ρ)'
            )


            # 7. 회귀분석 KPI 표시
            k1, k2, k3, k4, k5 = st.columns(5)

            k1.metric(
                corr_label,
                f'{correlation:.4f}'
            )

            k2.metric(
                r2_label,
                f'{r2:.4f}'
            )

            k3.metric(
                desc_label,
                f'{r2 * 100:.2f}%'
            )

            k4.metric(
                'Correlation p-value',
                f'{corr_p_value:.5f}'
            )

            k5.metric(
                'Sample Count',
                n
            )


            # 8. 회귀방정식 및 결정계수 표시
            fig_scatter.add_annotation(
                xref='paper',
                yref='paper',
                x=0.02,
                y=0.98,

                text=(
                    f'y = {slope:.5f}x {intercept:+.5f}'
                    f'<br>{r2_label} = {r2:.4f}'
                    f'<br>{corr_label} = {correlation:.4f}'
                    f'<br>p-value = {corr_p_value:.5f}'
                    f'<br>N = {n}'
                ),

                showarrow=False,
                align='left',

                font=dict(
                    size=10,
                    color='#333333'
                ),

                bordercolor='#CCCCCC',
                borderwidth=1,
                borderpad=10,
                bgcolor='rgba(255,255,255,0.9)'
            )


            # 9. 산점도 스타일 설정
            fig_scatter.update_traces(
                marker=dict(
                    size=11,
                    opacity=0.85
                ),
                selector=dict(mode='markers')
            )


            # 10. 회귀선 스타일 설정
            fig_scatter.update_traces(
                line=dict(
                    width=3,
                    color='#E45756'
                ),
                selector=dict(mode='lines')
            )


            # 11. 그래프 레이아웃 설정
            fig_scatter.update_layout(
                height=500,
                template='plotly_white',

                xaxis_title=x_label,
                yaxis_title=y_label,

                margin=dict(
                    l=30,
                    r=30,
                    t=60,
                    b=40
                )
            )


            # 12. 그래프 출력
            apply_plotly_style(fig_scatter)
            st.plotly_chart(
                fig_scatter,
                use_container_width=True
            )


            # 13. 분석 방식별 설명
            if method == 'pearson':

                st.caption(
                    'Pearson: 실제 공정 데이터를 기반으로 '
                    '선형회귀분석을 수행합니다.'
                )

            else:

                st.caption(
                    'Spearman: 실제 데이터를 순위로 변환하여 '
                    '회귀분석을 수행합니다. '
                    'Rank R²는 순위 데이터의 설명력이며, '
                    '실제 공정 물리량의 설명력과는 다릅니다.'
                )

        # 4. 통계 분석 결과
        st.subheader('Statistical Analysis Result')

        st.dataframe(
            df_target.style
            .background_gradient(
                subset=['Correlation'],
                cmap='RdBu_r',
                vmin=-1,
                vmax=1
            )
            .format({
                'Correlation': '{:.3f}',
                'Abs_Correlation': '{:.3f}',
                'p-value': '{:.5f}',
                'R2': '{:.3f}'
            }),
            use_container_width=True
        )

        # 5. 분석 결과 다운로드
        st.download_button(
            label='분석 결과 CSV 다운로드',
            data=df_rank.to_csv(
                index=False
            ).encode('utf-8-sig'),
            file_name='correlation_result.csv',
            mime='text/csv'
        )

    elif menu == menus[6]: #--------------------------------------------------------
        
        st.markdown("### OLS(Ordinary Least Squares, 최소제곱법)")
        st.markdown(
            """	
            실제 데이터 지점들과 모델 직선 사이의 거리(오차)의 제곱을 모두 더했을 때, <br>
            그 값이 최소가 되는 직선을 찾는 방법 <br> <br>
            """, unsafe_allow_html=True) 
        
        sel_target=['waf_cmean', 'waf_mean', 'waf_uniformity']
        chk_target = st.radio("target을 선택하세요:", sel_target, horizontal=True, index=0)
        chk_run = st.radio("recipe와 flow를 선택하세요:", ['recipe', 'flow'], horizontal=True, index=0)
        
        cols_recipe = df_recipe.columns[1:7].tolist() + [chk_target]  # recipe를 target에 맞춤 
        cols_flow = df_recipe.columns[7:13].tolist() + [chk_target]     # flow를 target에 맞춤 
    
        if chk_run == 'recipe':
            cols = cols_recipe
        else:
            cols = cols_flow
    
        cols = ['WaferNo'] + cols
    
        # OLS 회귀분석 (R2 반환값 추가)
        summary, df_result, coeff_df, r2 = pj2.OLS_pro(
            df_recipe[cols], chk_target
        )    
        
        # =====================================================
        # 차트 그리기
        # =====================================================
    
        fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    
        # 1. Actual vs Predicted 산점도
        actual = df_result['Actual_y']
        predicted = df_result['Predicted_y']
    
        axes[0].scatter(
            actual,
            predicted,
            color='blue',
            edgecolor='black',
            s=60,
            alpha=0.8
        )
    
        # 실제값 = 예측값 기준선 (y=x)
        min_val = min(actual.min(), predicted.min())
        max_val = max(actual.max(), predicted.max())
    
        axes[0].plot(
            [min_val, max_val],
            [min_val, max_val],
            color='red',
            linestyle='--',
            linewidth=2
        )
    
        axes[0].set_title(
            f'3) 모델이 얼마나 잘 맞췄나? (R2: {r2:.3f})'
        )
    
        axes[0].set_xlabel(f'Actual {chk_target}')
        axes[0].set_ylabel(f'Predicted {chk_target}')
    
    
        # 2. 설비 Input별 회귀계수 막대그래프
    
        # 상수항(const) 제외
        coef = coeff_df['Coefficient'].drop('const', errors='ignore')
    
        # 회귀계수 오름차순 정렬
        coef = coef.sort_values(ascending=True)
    
        axes[1].barh(
            coef.index,
            coef.values,
            color='skyblue',
            height=0.5
        )
    
        axes[1].set_title(
            '4) 어떤 인자가 가장 중요한가 (Standardized Coeff)'
        )
    
        axes[1].set_xlabel('Coefficient Value')
    
        # 회귀계수 0 기준선
        axes[1].axvline(
            x=0,
            color='gray',
            linewidth=0.8
        )
    
    
        # 3. 차트 간격 조정 및 Streamlit 출력
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
    
    
        # =====================================================
        # 기존 DataFrame 및 OLS 결과 출력
        # =====================================================
    
        st.write(f'ols model 예측{chk_run}, {len(df_result)}')
    
        st.dataframe(
            df_result.rename(columns={'diff': '차이(%)'})
                     .style.format({'차이(%)': '{:.2f}%'})
        )
    
        # p-value 과학적 표기법
        st.dataframe(
            coeff_df.style.format({
                "Coefficient": "{:.4f}",
                "Std. Error": "{:.4f}",
                "t-value": "{:.4f}",
                "p-value": "{:.2E}"
            })
        )
    
        st.write(summary)

    # [수정] 8. 시계열 자료: 간결한 화면 및 전체 Run 비교
    elif menu == menus[7]:
        try:
            df_ts = pj2.timeseries_data(df_pecvd, df_recipe)
        except (ValueError, KeyError) as exc:
            st.error(f"시간 데이터 연결 오류: {exc}")
            return
        runs = pj2.timeseries_wafer_list(df_ts)
        if not runs:
            st.warning("시계열 데이터가 없습니다.")
            return
        modes = {"웨이퍼별 설정값": "setpoint", "웨이퍼별 실측값": "actual",
                 "웨이퍼별 상세 분석": "detail",
                 "전체 Run 시계열 비교": "all_runs"}
        mode = modes[st.radio("분석 항목을 선택하세요.", list(modes))]
        params = list(pj2.TS_PARAMS)
        selected_runs = runs
        display = 'individual'
        fixed = True
        if mode in ('setpoint', 'actual'):
            c1, c2 = st.columns(2)
            if c1.button('전체 선택', key='ts_all'):
                st.session_state['ts_params'] = list(params)
            if c2.button('선택 해제', key='ts_none'):
                st.session_state['ts_params'] = []
            if 'ts_params' not in st.session_state:
                st.session_state['ts_params'] = ['Si2H6']
            params = st.multiselect('공정 인자 선택', params, key='ts_params')
            selected_runs = st.multiselect('웨이퍼 선택', runs, default=runs, key='ts_runs')
            displays = {'공정 인자별 묶음 (Run 비교)': 'individual', '전체 인자 중첩 (참고용)': 'raw'}
            display = displays[st.radio('그래프 표현 방식', list(displays))]
            fixed = st.checkbox('Run 간 Y축 범위 고정', value=True)
            if display == 'raw':
                st.caption('서로 다른 단위의 실제값을 중첩한 참고용 그래프입니다.')
        elif mode == 'detail':
            selected_runs = [st.selectbox('웨이퍼 선택', runs)]
            st.caption('6개 공정 인자의 설정값과 실측값을 비교합니다. 인자별 Y축 범위는 전체 Run 기준으로 고정됩니다.')
        else:
            st.caption('실제 공정 순서에 따라 Depo 측정값을 연결했습니다.')
        if not params or not selected_runs:
            st.caption('공정 인자와 웨이퍼를 선택하세요.')
        else:
            try:
                # [수정] 공정 인자별로 전체 선택 Run을 한 묶음으로 출력
                if mode in ('setpoint', 'actual') and display == 'individual':
                    for parameter in params:
                        st.markdown(
                            f'<h2 style="font-size:30px !important; font-weight:700; margin:18px 0 10px;">{parameter} ({pj2.TS_UNITS[parameter]})</h2>',
                            unsafe_allow_html=True
                        )
                        fig, _ = pj2.timeseries_pro(
                            df_ts, mode, [parameter], selected_runs, display, fixed,
                            scale_runs=runs if fixed else selected_runs)
                        st.pyplot(fig, use_container_width=True)
                        plt.close(fig)
                else:
                    fig, _ = pj2.timeseries_pro(
                        df_ts, mode, params, selected_runs, display, fixed,
                        scale_runs=runs if fixed else selected_runs)
                    st.pyplot(fig, use_container_width=True)
                    plt.close(fig)
            except ValueError as exc:
                st.warning(str(exc))

    # ==========================================================================
    # [추가 3] 9. 최적 레시피 도출 메뉴 UI 및 실행 로직 (기존 pass 대체)
    # ==========================================================================
    elif menu == menus[8]:
        st.markdown("### 다중회귀분석 기반 목표 두께 달성 및 균일도(Uniformity) 최적화")
        st.caption("※ Prerun1을 제외한 Run#1 ~ Run#18 (18개 Run) 데이터를 기반으로 두께·균일도 회귀모델을 학습하고 최적 레시피를 도출합니다.")

        # 1. 사용자 분석 조건 선택 UI
        col1, col2, col3 = st.columns([1.2, 1.2, 1.0])
        with col1:
            area_choice = st.radio(
                "1) 계측 포인트 범위 선택",
                [
                    "49-point 전체 평균 (waf_mean)",
                    "EE 제외 25-point 평균 (waf_cmean)",
                ],
                key="opt_area_mode",
            )
            area_mode = "total" if "49-point" in area_choice else "cmean"

        with col2:
            pressure_choice = st.radio(
                "2) Pressure 제약 조건 선택",
                [
                    "Pressure 고정 (2250 mTorr)",
                    "Pressure 자유 변경 (2250 ~ 2700 mTorr)",
                ],
                key="opt_pressure_mode",
            )
            pressure_mode = "fixed" if "고정" in pressure_choice else "free"

        with col3:
            target_thk = st.number_input(
                "3) 목표 평균 두께 Target (Å)",
                min_value=2800.0,
                max_value=4000.0,
                value=3300.0,
                step=10.0,
                key="opt_target_thk",
            )
            use_bounds = st.checkbox(
                "실험(DOE) 범위 내 탐색 제한",
                value=True,
                key="opt_use_bounds",
            )

        # 2. 최적 레시피 계산 실행
        df_opt, coef_df, df_run, metrics = pj2.optimal_recipe_pro(
            df_waf=df_waf,
            df_recipe=df_recipe,
            target_thk=target_thk,
            area_mode=area_mode,
            pressure_mode=pressure_mode,
            use_bounds=use_bounds,
        )

        if not metrics["success"]:
            st.warning(f"설정한 범위 내에서는 목표 두께({target_thk:.0f} Å)에 정확히 도달할 수 없습니다. Target 두께나 범위를 조정해 보세요.")

        # 3. 주요 KPI 지표 출력
        st.divider()
        k1, k2, k3, k4 = st.columns(4)
        k1.metric(
            "예측 평균 두께",
            f"{metrics['pred_thk']:.2f} Å",
            f"{metrics['pred_thk'] - target_thk:+.2f} Å (Target 대비)",
        )
        k2.metric(
            "예측 Uniformity",
            f"{metrics['pred_unif']:.2f} %",
            f"{metrics['pred_unif'] - metrics['base_unif']:+.2f} %p (BKM 대비)",
            delta_color="inverse",
        )
        k3.metric(
            "두께 회귀모델 R² (Adj. R²)",
            f"{metrics['r2_thk']:.4f} ({metrics['adj_r2_thk']:.4f})",
        )
        k4.metric(
            "균일도 회귀모델 R² (Adj. R²)",
            f"{metrics['r2_unif']:.4f} ({metrics['adj_r2_unif']:.4f})",
        )

        # 4. 도출된 최적 레시피 비교 테이블
        st.subheader("1) 도출된 최적 레시피 (Uniformity 최소화 조건)")
        st.dataframe(
            df_opt.style.format({
                "실험 최소값": "{:.0f}",
                "실험 최대값": "{:.0f}",
                "기존 기준(BKM)": "{:.0f}",
                "도출 최적 레시피": "{:.2f}",
                "변화량 (Δ)": "{:+.2f}",
            }),
            use_container_width=True,
            hide_index=True,
        )

        # 5. 회귀모델 종합 시각화 그래프
        st.subheader("2) 다중회귀분석 및 최적 파라미터 시각화")
        fig_opt = pj2.optimal_recipe_plot(df_opt, coef_df, df_run, metrics, target_thk)
        st.pyplot(fig_opt)
        plt.close(fig_opt)

        # 6. 회귀 방정식 및 상세 통계 파라미터 표
        st.subheader("3) 회귀 방정식 및 상세 분석 파라미터 (Prerun1 제외, Run#1~18)")
        c_thk = coef_df["THK_Coef"].values
        c_uni = coef_df["Unif_Coef"].values
        st.latex(
            rf"\widehat{{\text{{Thickness}}}} = {c_thk[0]:.2f} {c_thk[1]:+.4f}\,\text{{Si}}_2\text{{H}}_6 {c_thk[2]:+.4f}\,\text{{N}}_2\text{{O}} {c_thk[3]:+.4f}\,\text{{N}}_2 {c_thk[4]:+.4f}\,\text{{Pressure}} {c_thk[5]:+.4f}\,\text{{Power}} {c_thk[6]:+.4f}\,\text{{Temp}}"
        )
        st.latex(
            rf"\widehat{{\text{{Uniformity}}}}(\%) = {c_uni[0]:.4f} {c_uni[1]:+.5f}\,\text{{Si}}_2\text{{H}}_6 {c_uni[2]:+.5f}\,\text{{N}}_2\text{{O}} {c_uni[3]:+.5f}\,\text{{N}}_2 {c_uni[4]:+.5f}\,\text{{Pressure}} {c_uni[5]:+.5f}\,\text{{Power}} {c_uni[6]:+.5f}\,\text{{Temp}}"
        )

        def highlight_sig(v):
            return "color: #d9534f; font-weight: bold;" if v == "유의 (p<0.05)" else ""

        st.dataframe(
            coef_df.style.format({
                "THK_Coef": "{:.4f}",
                "THK_Std_Beta": "{:+.2f}",
                "THK_Std_Err": "{:.4f}",
                "THK_t": "{:+.2f}",
                "THK_p_value": lambda v: f"{v:.2E}" if v < 0.001 else f"{v:.4f}",
                "Unif_Coef": "{:.6f}",
                "Unif_Std_Beta": "{:+.3f}",
                "Unif_Std_Err": "{:.6f}",
                "Unif_t": "{:+.2f}",
                "Unif_p_value": lambda v: f"{v:.2E}" if v < 0.001 else f"{v:.4f}",
            }, na_rep="-").map(highlight_sig, subset=["THK_Sig", "Unif_Sig"]),
            use_container_width=True,
            hide_index=True,
        )
    # ==========================================================================
    # [추가] 10. 저증착 영역 방향성 분석
    elif menu == menus[9]:
        st.write('웨이퍼 중심에서 두께 하위 측정 지점들의 평균 좌표까지의 방향을 각도로 나타냅니다.')
        st.caption('12시 = 0°, 3시 = 90°, 6시 = 180°, 9시 = 270°. 시계 방향으로 계산합니다.')
        wafers = df_waf.columns[3:].tolist()
        if not wafers:
            st.warning('웨이퍼 두께 데이터가 없습니다.')
            return
        c1, c2 = st.columns(2)
        k = c1.radio('저증착 지점 개수', [3, 5, 7], index=1, horizontal=True)
        fixed = c2.checkbox('컬러 스케일 고정', value=True)
        selected = st.multiselect('웨이퍼 선택', wafers, default=wafers)
        result, points = pj2.low_thickness_direction_pro(df_waf, k)
        if not selected:
            selected = wafers
        st.subheader('WIW Low Thickness Direction Map')
        fig = pj2.low_thickness_map_pro(result, points, selected, fixed)
        st.pyplot(fig)
        plt.close(fig)
        st.subheader('Run별 방향각 비교')
        fig = pj2.low_thickness_angle_plot(result)
        st.pyplot(fig)
        plt.close(fig)
        st.subheader('방향성 분석 결과')
        st.dataframe(result.reset_index().style.format({c: '{:.2f}' for c in result.columns if c != 'Point Count'}, na_rep='-'), use_container_width=True, hide_index=True)
        st.download_button('방향성 분석 결과 CSV 다운로드', result.to_csv().encode('utf-8-sig'), file_name='low_thickness_direction.csv', mime='text/csv')
        st.caption('평균 좌표가 중심과 일치하거나 유효한 지점이 부족하면 각도를 산출하지 않습니다. 두께가 같은 지점은 site 순서로 선택합니다.')
        st.caption('이 각도는 저증착 영역의 위치를 나타내며 실제 웨이퍼 정렬 오차를 직접 측정한 값은 아닙니다.')

if __name__ == "__main__": # 전체(external terminal) 실행을 했나?
     if st.runtime.exists():
         main()
     else:
         sys.argv = ['streamlit', "run", sys.argv[0]]
         sys.exit(stcli.main())      



