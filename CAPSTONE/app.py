"""Interactive Streamlit application for virtual-memory page replacement."""

from __future__ import annotations

import random
from io import BytesIO

import matplotlib.pyplot as plt
import streamlit as st

from algorithms import ALGORITHMS
from algorithms.metrics import validate_input
from components.comparison import render_comparison
from components.dashboard import render_dashboard
from components.simulator import render_step_by_step, trace_frame
from components.visualizations import CHARTS, create_chart
from reports.report_generator import comparison_csv, create_pdf_report, simulation_csv


st.set_page_config(page_title="Virtual Memory Simulator", page_icon="🧠", layout="wide")

with open("assets/style.css", encoding="utf-8") as stylesheet:
    st.markdown(f"<style>{stylesheet.read()}</style>", unsafe_allow_html=True)

st.sidebar.title("🧠 VM Simulator")
page = st.sidebar.radio(
    "Navigation",
    ["Home", "About Project", "Reference String", "Memory Allocation", "Run Simulation",
     "Algorithm Comparison", "Performance Analysis", "Download Reports"],
)
if "pending_reference_text" in st.session_state:
    st.session_state["reference_text"] = st.session_state.pop("pending_reference_text")
dark_theme = st.sidebar.toggle("Dark theme", value=False)
if dark_theme:
    st.markdown(
        "<style>.stApp,[data-testid='stAppViewContainer']{background:#101b2a;color:#e6edf5}"
        ".main .block-container h1,.main .block-container h2,.main .block-container h3,"
        ".main .block-container p,.main .block-container label{color:#e6edf5}"
        "[data-testid='stMetric']{background:#19283a;border-color:#2b4057;color:#e6edf5}"
        "[data-testid='stHeader']{background:rgba(16,27,42,.8)}"
        ".algorithm-card,.result-callout{background:#19283a;border-color:#2b4057}"
        ".algorithm-card h3,.algorithm-card p,.algorithm-subtitle,.callout-detail{color:#b9c8d8}"
        ".frame-card{background:#192f43;color:#e6edf5}"
        "[data-testid='stDataFrame']{filter:brightness(.9)}</style>",
        unsafe_allow_html=True,
    )

with st.sidebar.expander("Workload controls", expanded=True):
    if "reference_text" not in st.session_state:
        st.session_state["reference_text"] = "7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2"
    reference_text = st.text_input(
        "Page references (comma or space separated)",
        key="reference_text",
    )
    frame_count = st.selectbox(
        "Memory frames", [2, 3, 4, 5, "Custom"],
        index=1, key="frame_choice",
    )
    if frame_count == "Custom":
        frame_count = st.number_input("Custom frame count", min_value=1, max_value=64, value=3, step=1)
    st.caption("Input values are non-negative integer page numbers.")
    if st.button("Run now", width="stretch"):
        st.session_state["run_requested"] = True

if "simulation_count" not in st.session_state:
    st.session_state["simulation_count"] = 0

def parse_references(value: str) -> list[int]:
    tokens = value.replace(",", " ").split()
    if not tokens:
        raise ValueError("Enter at least one page reference.")
    try:
        return [int(token) for token in tokens]
    except ValueError as error:
        raise ValueError("References must be whole numbers separated by commas or spaces.") from error


def run_all(references: list[int], frames: int) -> dict:
    validate_input(references, frames)
    return {name: algorithm(references, frames) for name, algorithm in ALGORITHMS.items()}


def save_run(references: list[int], frames: int) -> None:
    st.session_state["results"] = run_all(references, frames)
    st.session_state["last_references"] = references
    st.session_state["last_frame_count"] = frames
    st.session_state["simulation_count"] += 1
    st.session_state.pop("run_error", None)


if st.session_state.pop("run_requested", False):
    try:
        save_run(parse_references(reference_text), int(frame_count))
    except ValueError as error:
        st.session_state["run_error"] = str(error)
if st.session_state.get("run_error"):
    st.error(st.session_state.pop("run_error"))


if page == "Reference String":
    st.title("Reference String")
    st.write("Enter a workload manually or generate reproducible random page requests.")
    with st.form("random-reference-form"):
        cols = st.columns(4)
        length = cols[0].number_input("Length", min_value=1, max_value=500, value=20)
        minimum = cols[1].number_input("Minimum page", min_value=0, max_value=1_000_000, value=0)
        maximum = cols[2].number_input("Maximum page", min_value=0, max_value=1_000_000, value=9)
        seed = cols[3].number_input("Seed (optional; -1 for random)", min_value=-1, value=42)
        generate = st.form_submit_button("Generate reference string")
    if generate:
        if minimum > maximum:
            st.error("Minimum page must be less than or equal to maximum page.")
        else:
            generator = random.Random(None if seed == -1 else seed)
            generated = [generator.randint(minimum, maximum) for _ in range(length)]
            st.session_state["pending_reference_text"] = ", ".join(map(str, generated))
            st.rerun()
    st.text_area("Current reference string", st.session_state.get("reference_text", reference_text), height=100)

elif page == "Memory Allocation":
    st.title("Memory Frame Allocation")
    st.write(
        "Choose the frame count in the sidebar, then allocate memory to watch real page requests "
        "load into frames and trigger replacements."
    )
    try:
        current_references = parse_references(reference_text)
        reference_error = None
    except ValueError as error:
        current_references = []
        reference_error = str(error)
    overview = st.columns(3)
    overview[0].metric("Allocated frames", int(frame_count))
    overview[1].metric("Reference requests", len(current_references))
    overview[2].metric("Available policies", len(ALGORITHMS))

    if st.button("Allocate frames and run simulation", type="primary", width="stretch"):
        try:
            save_run(current_references, int(frame_count))
        except ValueError as error:
            st.error(str(error))

    results = st.session_state.get("results")
    allocation_matches = (
        reference_error is None
        and
        results
        and st.session_state.get("last_references") == current_references
        and st.session_state.get("last_frame_count") == int(frame_count)
    )
    if not allocation_matches:
        if reference_error:
            st.warning(reference_error)
        else:
            st.info("Set your workload and frame count in the sidebar, then select **Allocate frames and run simulation**.")
    else:
        st.markdown("### Live frame contents")
        selected = st.selectbox("Replacement policy", list(results), key="allocation_algorithm")
        result = results[selected]
        step_number = st.slider(
            "Page request step",
            min_value=1,
            max_value=len(result["trace"]),
            value=len(result["trace"]),
            key="allocation_step",
        )
        step = result["trace"][step_number - 1]
        outcome = "HIT" if step["hit"] else "FAULT"
        st.markdown(
            f'<div class="step-status {"step-hit" if step["hit"] else "step-fault"}">'
            f'<span class="step-status-icon">{"✓" if step["hit"] else "!"}</span>'
            f'<div><strong>PAGE {outcome}</strong><span>Step {step_number} · requested page '
            f'{step["page"]}'
            f'{" · replaced page " + str(step["replaced"]) if step["replaced"] is not None else ""}'
            f'</span></div></div>',
            unsafe_allow_html=True,
        )
        frame_columns = st.columns(int(frame_count))
        for index, (column, resident) in enumerate(zip(frame_columns, step["frames"]), start=1):
            column.markdown(
                f'<div class="frame-card"><span>FRAME {index:02}</span>'
                f'<strong>{resident if resident is not None else "—"}</strong></div>',
                unsafe_allow_html=True,
            )
        summary = st.columns(4)
        summary[0].metric("Page faults", result["page_faults"])
        summary[1].metric("Page hits", result["page_hits"])
        summary[2].metric("Fault rate", f'{result["page_fault_rate"]:.1f}%')
        summary[3].metric("Hit ratio", f'{result["page_hit_ratio"]:.1f}%')
        with st.expander("View allocation trace"):
            st.dataframe(trace_frame(result), hide_index=True, width="stretch")

elif page == "About Project":
    st.title("About the Project")
    st.markdown("""
    **Virtual memory** lets an operating system provide processes with an address space larger
    than available physical memory. Memory is divided into fixed-size **pages** and physical
    memory into **frames**. A **page hit** means the requested page is resident; a **page fault**
    means it must be loaded, potentially evicting another page. A **replacement algorithm**
    chooses the victim when all frames are occupied.

    ### Algorithms
    - **FIFO:** evicts the page loaded earliest. It is simple and inexpensive, but may evict a
      frequently used page and can exhibit Belady's anomaly.
    - **LRU:** evicts the page unused for the longest time. It uses recent history and often
      performs well, but exact recency tracking has implementation overhead.
    - **Optimal:** evicts the page whose next use is farthest away (or never occurs again).
      It gives the minimum possible faults for a known reference string, but future references
      are not available to real operating systems; it is primarily a benchmark.
    """)

elif page == "Home":
    try:
        current_references = parse_references(reference_text)
    except ValueError:
        current_references = []
    render_dashboard(
        st.session_state["simulation_count"],
        st.session_state.get("results"),
        current_references,
        int(frame_count),
    )
    st.markdown("### Available algorithms")
    st.write("FIFO · LRU · Optimal")

elif page == "Run Simulation":
    st.title("Run Simulation")
    st.caption(f"Selected frames: {frame_count}")
    run_clicked = st.button("Run FIFO, LRU and Optimal", type="primary")
    if st.session_state.pop("run_requested", False):
        run_clicked = True
    if run_clicked:
        try:
            save_run(parse_references(reference_text), int(frame_count))
        except ValueError as error:
            st.error(str(error))

    results = st.session_state.get("results")
    if results:
        names = list(results)
        selected = st.selectbox("Algorithm trace", names)
        result = results[selected]
        metrics = st.columns(5)
        metrics[0].metric("Requests", result["total_requests"])
        metrics[1].metric("Faults", result["page_faults"])
        metrics[2].metric("Hits", result["page_hits"])
        metrics[3].metric("Fault rate", f"{result['page_fault_rate']:.2f}%")
        metrics[4].metric("Hit ratio", f"{result['page_hit_ratio']:.2f}%")
        render_step_by_step(selected, result)

elif page == "Algorithm Comparison":
    st.title("Algorithm Comparison")
    render_comparison(st.session_state.get("results", {}))

elif page == "Performance Analysis":
    st.title("Performance Analysis")
    results = st.session_state.get("results", {})
    if results:
        st.write("Rates use all requests in the latest run. Runtime is measured in Python with `perf_counter`.")
        for metric in CHARTS:
            figure = create_chart(results, metric)
            st.pyplot(figure, width="stretch")
            plt.close(figure)
    else:
        st.info("Run a simulation to view measured performance.")

elif page == "Download Reports":
    st.title("Download Reports")
    results = st.session_state.get("results", {})
    if not results:
        st.info("Run a simulation before downloading reports.")
    else:
        references = st.session_state["last_references"]
        frames = st.session_state["last_frame_count"]
        st.download_button("Download simulation trace (CSV)", simulation_csv(results),
                           "simulation_results.csv", "text/csv", width="stretch")
        st.download_button("Download comparison (CSV)", comparison_csv(results),
                           "performance_comparison.csv", "text/csv", width="stretch")
        chart_cols = st.columns(len(CHARTS))
        for column, metric in zip(chart_cols, CHARTS):
            figure = create_chart(results, metric)
            buffer = BytesIO()
            figure.savefig(buffer, format="png", dpi=160, bbox_inches="tight")
            plt.close(figure)
            key = metric.lower().replace(" ", "_")
            column.download_button(f"{metric} PNG", buffer.getvalue(), f"{key}.png",
                                  "image/png", width="stretch")
        st.download_button("Download complete report (PDF)", create_pdf_report(references, frames, results),
                           "virtual_memory_simulation_report.pdf", "application/pdf",
                           type="primary", width="stretch")
