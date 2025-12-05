import streamlit as st
from agent_essay.workflow import run_workflow


st.set_page_config(page_title="ESSAY Writer")
st.title("ESSAY Writer Agent")
st.header("ESSAY Writer")
st.write(
    "Plan, research and write Essay by LangGraph_based Agent"
    "Provide a topic, count of words and revision number with optional notes and downloading result"
)
with st.form("essay form",clear_on_submit=False):
    topic =st.text_input("Essay Topic/Title",placeholder="for example: climate change")
    word_target=st.number_input("Essay Word Number",min_value=200,value=600,step=50)
    revision_max = st.number_input("Revision Number", min_value=1, value=3, step=1)
    notes=st.text_area("Additional Notes",placeholder="Tone, audience, citation needs, angles to highlight, etc.")
    submitted = st.form_submit_button("Submit")

if submitted:
    if not topic.strip():
        st.error("Please enter a topic.")
    else:
        with st.spinner("Running planner, researcher, generator, and reflection agents..."):
            state = run_workflow(topic.strip(),int(word_target),int(revision_max),notes.strip() or None)
        st.success("Essay generated!")
        st.subheader(f"Revision")
        st.markdown({revision_max},unsafe_allow_html=True)

        st.subheader(f"Outline")
        st.markdown(state['outline'])

        st.subheader(f"Research Notes")
        st.markdown(state['research'])

        st.subheader("Essay Draft")
        st.markdown(state["draft"])

        st.subheader("Reflection & Research Critique")
        st.markdown(state["critique"])
# else:
#     st.write("You need to submit at least one essay before submitting.")


