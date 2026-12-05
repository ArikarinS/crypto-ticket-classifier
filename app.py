"""Interactive Streamlit dashboard for the synthetic crypto ticket classifier."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from src.classifier import load_tickets
from src.dashboard_data import build_dataset_metrics, build_ticket_records


ROOT = Path(__file__).resolve().parent
DATASETS = {
    "Development (30)": ROOT / "data" / "tickets.json",
    "Tuning (20)": ROOT / "data" / "tuning_tickets.json",
    "Held-out challenge v1 (20)": ROOT / "data" / "holdout_v1.json",
}
DISPLAY_COLUMNS = {
    "ticket_id": "Ticket ID",
    "scenario": "Scenario",
    "expected_category": "Reference category",
    "predicted_category": "Predicted category",
    "expected_priority": "Reference priority",
    "predicted_priority": "Predicted priority",
    "expected_sentiment": "Reference sentiment",
    "predicted_sentiment": "Predicted sentiment",
    "expected_escalation": "Reference escalation",
    "predicted_escalation": "Predicted escalation",
    "expected_human_review": "Expected human review",
    "predicted_human_review": "Predicted human review",
    "exact_match": "All fields match",
    "mismatch_fields": "Mismatched fields",
}


st.set_page_config(
    page_title="Crypto Ticket Classifier | Evaluation",
    page_icon="🧪",
    layout="wide",
)

st.title("Crypto Ticket Classifier")
st.caption(
    "Evaluation dashboard · Deterministic rule-based baseline · "
    "Synthetic portfolio data only"
)

st.sidebar.header("Dashboard controls")
selected_dataset = st.sidebar.selectbox("Dataset", list(DATASETS))
show_mismatches = st.sidebar.checkbox("Show mismatches only", value=False)
category_options = ["All"] + sorted(
    {"Transaction", "Wallet", "Network", "Security", "Account", "Other"}
)
selected_category = st.sidebar.selectbox("Reference category", category_options)
priority_options = ["All", "P1", "P2", "P3", "P4"]
selected_priority = st.sidebar.selectbox("Predicted priority", priority_options)
review_options = ["All", "Required", "Not required"]
selected_review = st.sidebar.selectbox("Expected human review", review_options)

try:
    tickets = load_tickets(DATASETS[selected_dataset])
    records = build_ticket_records(tickets)
    metrics = build_dataset_metrics(tickets)
except (OSError, ValueError, KeyError) as exc:
    st.error(f"Unable to load or evaluate this dataset: {exc}")
    st.stop()

frame = pd.DataFrame(records)

if show_mismatches:
    frame = frame.loc[~frame["exact_match"]]
if selected_category != "All":
    frame = frame.loc[frame["expected_category"] == selected_category]
if selected_priority != "All":
    frame = frame.loc[frame["predicted_priority"] == selected_priority]
if selected_review == "Required":
    frame = frame.loc[frame["expected_human_review"]]
elif selected_review == "Not required":
    frame = frame.loc[~frame["expected_human_review"]]

if selected_dataset.startswith("Held-out"):
    st.warning(
        "This is a small, separately authored synthetic challenge set. "
        "It was curated to probe the known keyword-rule approach; it is not "
        "a blind, random or statistically representative sample."
    )
elif selected_dataset.startswith("Tuning"):
    st.info(
        "This dataset was reviewed during rule refinement. Its score is a "
        "tuning result, not an independent estimate of performance."
    )
else:
    st.info(
        "This dataset was used during classifier development. Its score is "
        "a development result, not an independent estimate of performance."
    )

st.subheader(f"Results · {selected_dataset}")
total = metrics["exact_match"]["total_tickets"]
exact = metrics["exact_match"]["correct_tickets"]
agreement = metrics["exact_match"]["accuracy"]

metric_columns = st.columns(4)
metric_columns[0].metric("Tickets", total)
metric_columns[1].metric("Exact matches", f"{exact}/{total}", f"{agreement:.0%} agreement")
metric_columns[2].metric("Field mismatches", metrics["mismatch_count"])
metric_columns[3].metric("Classifier", "Rules v3.1")

left, right = st.columns([1, 1])
with left:
    st.markdown("#### Agreement by field")
    field_rows = [
        {
            "Field": field.replace("_", " ").title(),
            "Agreement": result["accuracy"],
            "Correct": result["correct"],
            "Total": result["total"],
        }
        for field, result in metrics["field_metrics"].items()
    ]
    field_frame = pd.DataFrame(field_rows).set_index("Field")
    field_frame["Agreement (%)"] = field_frame.pop("Agreement") * 100
    st.bar_chart(field_frame[["Agreement (%)"]])
    st.dataframe(
        field_frame.reset_index(),
        hide_index=True,
        use_container_width=True,
    )

with right:
    st.markdown("#### Category confusion matrix")
    matrix_data = metrics["category_confusion_matrix"]
    labels = matrix_data["labels"]
    matrix = pd.DataFrame(
        matrix_data["counts"],
        index=labels,
        columns=labels,
    ).T
    matrix.index.name = "Reference category"
    st.dataframe(matrix, use_container_width=True)

st.divider()
st.subheader("Ticket-level comparison")
st.caption(
    f"Showing {len(frame)} of {len(records)} tickets after applying the sidebar filters."
)

if frame.empty:
    st.info("No tickets match the selected filters.")
else:
    visible_columns = [column for column in DISPLAY_COLUMNS if column in frame.columns]
    visible = frame[visible_columns].rename(columns=DISPLAY_COLUMNS)
    st.dataframe(
        visible,
        hide_index=True,
        use_container_width=True,
        height=420,
    )

    ticket_ids = frame["ticket_id"].tolist()
    selected_ticket_id = st.selectbox(
        "Inspect a ticket",
        ticket_ids,
        format_func=lambda ticket_id: (
            f"{ticket_id} · "
            + ("Exact match" if bool(frame.loc[frame["ticket_id"] == ticket_id, "exact_match"].iloc[0])
               else "Mismatch")
        ),
    )
    ticket_row = frame.loc[frame["ticket_id"] == selected_ticket_id].iloc[0]

    st.markdown("#### Ticket details")
    st.write(ticket_row["message"])

    if bool(ticket_row["exact_match"]):
        st.success("All five classification fields match the reference labels.")
    else:
        st.error(
            "Mismatched fields: "
            + str(ticket_row["mismatch_fields"])
        )

    comparison_rows = []
    for field in ("category", "priority", "sentiment", "escalation", "human_review"):
        comparison_rows.append(
            {
                "Field": field.replace("_", " ").title(),
                "Reference": ticket_row[f"expected_{field}"],
                "Classifier": ticket_row[f"predicted_{field}"],
                "Match": ticket_row[f"expected_{field}"] == ticket_row[f"predicted_{field}"],
            }
        )
    st.dataframe(
        pd.DataFrame(comparison_rows),
        hide_index=True,
        use_container_width=True,
    )

    st.markdown("**Classifier explanation**")
    st.write(ticket_row["reason"])

csv_frame = frame.rename(columns=DISPLAY_COLUMNS)
st.download_button(
    "Download filtered results as CSV",
    data=csv_frame.to_csv(index=False).encode("utf-8"),
    file_name="crypto-ticket-classifier-results.csv",
    mime="text/csv",
)

with st.expander("About the measurements and limitations"):
    st.markdown(
        """
        - **Exact match** means category, priority, sentiment, escalation and
          human-review flag all agree with the manually authored reference labels.
        - **Field agreement** is calculated independently for each of those five fields.
        - The confusion matrix compares reference category (rows) with predicted
          category (columns).
        - The classifier uses deterministic phrase rules. It is not an AI model.
        - All examples are synthetic. Results do not represent production accuracy,
          real customer outcomes or live support performance.
        - Human-review flags are recommendations for this prototype, not automated
          security decisions or actions.
        """
    )

st.caption(
    "Portfolio prototype · No external model/API calls · "
    "No production ticketing integration · No customer data"
)
