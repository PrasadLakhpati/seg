import io
import matplotlib.figure
import streamlit as st
import plotly.graph_objects as go
from core.groq_insights import get_chart_insights_from_data


# Optional: only needed if you export images later
def fig_to_bytes(fig):
    buf = io.BytesIO()

    if isinstance(fig, matplotlib.figure.Figure):
        fig.savefig(buf, format="png", bbox_inches="tight")

    elif isinstance(fig, go.Figure):
        buf.write(fig.to_image(format="png"))  # requires kaleido

    buf.seek(0)
    return buf.read()


def show_chart_with_ai(fig, title, labels, values, key):
    st.subheader(title)

    # ===== SMART RENDERER =====
    if isinstance(fig, matplotlib.figure.Figure):
        st.pyplot(fig, clear_figure=True)

    elif isinstance(fig, go.Figure):
        st.plotly_chart(fig, use_container_width=True, key=f"{key}_plotly")

    else:
        st.warning("Unsupported chart type")
        return

    # ===== AI INSIGHTS BUTTON =====
    if st.button(f"🤖 Insights for {title}", key=key):
        with st.spinner("Analyzing with Groq..."):
            insight = get_chart_insights_from_data(title, labels, values)
            st.success(insight)
