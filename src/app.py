import requests, json, os
import streamlit as st

API = os.getenv("ACA_API", "http://127.0.0.1:8000")

st.set_page_config(page_title="AI Code Analyst", layout="wide")
st.title("AI Code Analyst (Local & Free)")

with st.sidebar:
    st.header("Repository")
    git_url = st.text_input("Git URL", placeholder="https://github.com/psf/black.git")
    col1, col2 = st.columns(2)
    repo_id = st.session_state.get("repo_id")

    if col1.button("Clone & Register"):
        r = requests.post(f"{API}/repos", json={"git_url": git_url, "branch":"main", "name":"auto"})
        r.raise_for_status()
        repo_id = r.json()["repo_id"]
        st.session_state["repo_id"] = repo_id
        st.success(f"Repo registered: id={repo_id}")

    uploaded = st.file_uploader("Or upload .zip", type=["zip"])
    if uploaded and col2.button("Upload"):
        files = {"file": (uploaded.name, uploaded.read(), "application/zip")}
        r = requests.post(f"{API}/upload/zip", files=files)
        r.raise_for_status()
        st.success("Zip uploaded. Now index via sidebar.")

    if st.button("Index (force)"):
        if not repo_id:
            st.error("Need a repo_id (clone first).")
        else:
            r = requests.post(f"{API}/repos/{repo_id}/index", params={"force":1})
            st.write(r.json())

st.divider()
st.subheader("Ask a question")

q = st.text_input("Question", value="Which modules normalize strings and quotes? Point me to exact ranges.")
only = st.text_input('Only globs (comma)', value="src/black/**")
exclude = st.text_input('Exclude globs (comma)', value="tests/**,docs/**,examples/**")
keywords = st.text_input('Keyword prefilter (comma)', value="string,quote,normalize,escape,docstring")
top_k = st.slider("Top-k", 4, 20, 8)

colA, colB, colC = st.columns(3)
if colA.button("Answer (+ slices)"):
    payload = {
        "repo_id": st.session_state.get("repo_id"),
        "question": q,
        "top_k": top_k,
        "only": [g.strip() for g in only.split(",") if g.strip()],
        "exclude": [g.strip() for g in exclude.split(",") if g.strip()],
        "keywords_any": [k.strip() for k in keywords.split(",") if k.strip()],
        "prefer_structured": True
    }
    r = requests.post(f"{API}/qa", json=payload)
    st.write(r.json())

if colB.button("Structured JSON"):
    payload = {
        "repo_id": st.session_state.get("repo_id"),
        "question": q,
        "top_k": top_k,
        "only": [g.strip() for g in only.split(",") if g.strip()],
        "exclude": [g.strip() for g in exclude.split(",") if g.strip()],
        "keywords_any": [k.strip() for k in keywords.split(",") if k.strip()],
    }
    r = requests.post(f"{API}/qa/structured", json=payload)
    st.code(json.dumps(r.json(), indent=2), language="json")

if colC.button("Debug slices"):
    payload = {
        "repo_id": st.session_state.get("repo_id"),
        "question": q,
        "top_k": top_k,
        "only": [g.strip() for g in only.split(",") if g.strip()],
        "exclude": [g.strip() for g in exclude.split(",") if g.strip()],
        "keywords_any": [k.strip() for k in keywords.split(",") if k.strip()],
    }
    r = requests.post(f"{API}/qa/debug", json=payload)
    for row in r.json().get("results", []):
        st.write(f"**{row['path']}:{row['start_line']}-{row['end_line']}**")
        if row.get("preview"):
            st.code("\n".join(row["preview"]), language="python")
