# import uuid
# import matplotlib.figure
# import plotly.graph_objects as go
# import streamlit as st
# from core.groq_insights import get_chart_insights_from_data


# def show_chart_with_ai(fig, title, labels, values, key):
#     st.subheader(title)

#     # ===== Unique runtime-safe keys =====
#     unique_id = str(uuid.uuid4())[:8]  # short unique id
#     plotly_key = f"{key}_{unique_id}_plotly"
#     button_key = f"{key}_{unique_id}_btn"

#     # ===== Render chart =====
#     if isinstance(fig, matplotlib.figure.Figure):
#         st.pyplot(fig, clear_figure=True)

#     elif isinstance(fig, go.Figure):
#         st.plotly_chart(fig, use_container_width=True, key=plotly_key)

#     else:
#         st.warning("Unsupported chart type")
#         return

#     # ===== AI Button =====
#     if st.button(f"🤖 Insights for {title}", key=button_key):
#         with st.spinner("Analyzing with Groq..."):
#             insight = get_chart_insights_from_data(title, labels, values)
#             st.success(insight)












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


# import io
# import matplotlib
# import streamlit as st
# # from core.groq_insights import get_chart_insights
# from core.groq_insights import get_chart_insights_from_data
# import plotly.graph_objects as go


# def fig_to_bytes(fig):
#     buf = io.BytesIO()
#     fig.savefig(buf, format="png", bbox_inches="tight")
#     buf.seek(0)
#     return buf.read()


# def show_chart_with_ai(fig, title, labels, values, key):
#     st.subheader(title)
#     st.pyplot(fig)

#     # Render chart safely
#     if isinstance(fig, matplotlib.figure.Figure):
#         st.pyplot(fig)
#     elif isinstance(fig, go.Figure):
#         st.plotly_chart(fig, use_container_width=True)
#     else:
#         st.write("Unsupported chart type")

#     if st.button(f"🤖 Insights for {title}", key=key):
#         with st.spinner("Analyzing with Groq..."):
#             insight = get_chart_insights_from_data(
#                 title, labels, values
#             )
#             st.success(insight)


# def show_chart_with_ai(fig, title, key):
#     """Reusable chart + AI insight component"""

#     st.subheader(title)
#     st.pyplot(fig)

#     img_bytes = fig_to_bytes(fig)

#     # Unique button per chart
#     if st.button(f"🤖 Generate Insights", key=key):
#         with st.spinner("Analyzing chart with AI..."):
#             insight = get_chart_insights(img_bytes)

#         st.markdown("### AI Insight")
#         st.info(insight)