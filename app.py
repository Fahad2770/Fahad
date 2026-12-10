from pathlib import Path
import streamlit as st
import pandas as pd
from datetime import date

st.set_page_config(
    page_title="Daily Mess & Expense Tracker",
    page_icon="🍽️",
    layout="centered",
)

st.title("🍽️ Daily Mess & Expense Tracker")
st.caption("Local CSV persistence, inline edit/delete, category filters & roti ledger")

DATA_DIR = Path(__file__).parent
EXPENSES_CSV = DATA_DIR / "expenses.csv"
ROTIS_CSV = DATA_DIR / "rotis.csv"

CATEGORIES = [
    "Sabzi",
    "Salan",
    "Chay",
    "Izafi Saman",
    "Helping Items",
    "Barra khana",
    "Chawal",
    "Pani",
    "Wifi Bill",
]

INITIAL_EXPENSES = [
    {"Date": "2026-11-27", "Item": "krayah", "Type": "Helping Items", "Qty": 1.0, "Unit_Price": 40.00, "Amount": 40.00},
    {"Date": "2026-11-27", "Item": "palak", "Type": "Sabzi", "Qty": 6.0, "Unit_Price": 1.50, "Amount": 9.00},
    {"Date": "2026-11-27", "Item": "dhanya", "Type": "Sabzi", "Qty": 2.0, "Unit_Price": 1.00, "Amount": 2.00},
    {"Date": "2026-11-27", "Item": "mirch", "Type": "Sabzi", "Qty": 2.0, "Unit_Price": 8.00, "Amount": 16.00},
    {"Date": "2026-11-27", "Item": "aalo(thyla)", "Type": "Sabzi", "Qty": 2.0, "Unit_Price": 14.00, "Amount": 28.00},
    {"Date": "2026-11-27", "Item": "Chicken (1200g)", "Type": "Salan", "Qty": 10.0, "Unit_Price": 13.50, "Amount": 134.99},
    {"Date": "2026-11-27", "Item": "Gosht", "Type": "Salan", "Qty": 20.0, "Unit_Price": 20.00, "Amount": 400.00},
    {"Date": "2026-11-27", "Item": "milk pack", "Type": "Chay", "Qty": 305.0, "Unit_Price": 1.00, "Amount": 304.95},
    {"Date": "2026-11-27", "Item": "ghee ka teen", "Type": "Salan", "Qty": 1.0, "Unit_Price": 120.00, "Amount": 120.00},
    {"Date": "2026-12-01", "Item": "gass slender", "Type": "Salan", "Qty": 2.0, "Unit_Price": 40.00, "Amount": 80.00},
    {"Date": "2026-12-05", "Item": "chat Patti", "Type": "Chay", "Qty": 2.0, "Unit_Price": 25.25, "Amount": 50.50},
    {"Date": "2026-12-07", "Item": "wifi bill", "Type": "Wifi Bill", "Qty": 1.0, "Unit_Price": 383.33, "Amount": 383.33},
]

INITIAL_ROTIS = [
    {"Date": "2026-12-01", "Day": "mangal", "Subah": 6, "Sham": 7},
    {"Date": "2026-12-02", "Day": "budh", "Subah": 5, "Sham": 6},
    {"Date": "2026-12-03", "Day": "jumyrat", "Subah": 5, "Sham": 6},
    {"Date": "2026-12-04", "Day": "jumah", "Subah": 5, "Sham": 2},
    {"Date": "2026-12-05", "Day": "haftah", "Subah": 5, "Sham": 7},
    {"Date": "2026-12-06", "Day": "itwar", "Subah": 6, "Sham": 8},
    {"Date": "2026-12-07", "Day": "sumowar", "Subah": 7, "Sham": 0},
]


def normalize_expenses(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["Date"] = df["Date"].astype(str)
    df["Item"] = df["Item"].astype(str)
    df["Type"] = df["Type"].where(df["Type"].isin(CATEGORIES), CATEGORIES[0])
    df["Qty"] = pd.to_numeric(df["Qty"], errors="coerce").fillna(0.0)
    df["Unit_Price"] = pd.to_numeric(df["Unit_Price"], errors="coerce").fillna(0.0)
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce").fillna(0.0).round(2)
    return df[["Date", "Item", "Type", "Qty", "Unit_Price", "Amount"]]


def normalize_rotis(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["Date"] = df["Date"].astype(str)
    df["Day"] = df["Day"].astype(str)
    df["Subah"] = pd.to_numeric(df["Subah"], errors="coerce").fillna(0).astype(int)
    df["Sham"] = pd.to_numeric(df["Sham"], errors="coerce").fillna(0).astype(int)
    return df[["Date", "Day", "Subah", "Sham"]]


def load_or_init_csv(path: Path, seed_records: list[dict], normalizer) -> pd.DataFrame:
    if path.exists():
        loaded = pd.read_csv(path)
        return normalizer(loaded)
    seeded = normalizer(pd.DataFrame(seed_records))
    seeded.to_csv(path, index=False)
    return seeded


def save_csv(df: pd.DataFrame, path: Path, normalizer) -> pd.DataFrame:
    cleaned = normalizer(df)
    cleaned.to_csv(path, index=False)
    return cleaned


if "expenses_df" not in st.session_state:
    st.session_state.expenses_df = load_or_init_csv(
        EXPENSES_CSV, INITIAL_EXPENSES, normalize_expenses
    )

if "rotis_df" not in st.session_state:
    st.session_state.rotis_df = load_or_init_csv(
        ROTIS_CSV, INITIAL_ROTIS, normalize_rotis
    )

# 1. Add New Expense Form
with st.expander("➕ Add New Expense", expanded=False):
    with st.form("expense_form", clear_on_submit=True):
        entry_date = st.date_input("Date", value=date.today())
        item_name = st.text_input("Item Name", placeholder="e.g., piaz, dahi, pani")
        col1, col2 = st.columns(2)
        with col1:
            category = st.selectbox("Type", CATEGORIES)
        with col2:
            qty = st.number_input("Quantity", min_value=0.0, value=1.0, step=0.5)

        col3, col4 = st.columns(2)
        with col3:
            unit_price = st.number_input("Amount per Item (ر.س.)", min_value=0.0, value=0.0, step=0.5)
        with col4:
            manual_total = st.number_input("Total Override (0 = auto)", min_value=0.0, value=0.0, step=0.5)

        submitted = st.form_submit_button("Save to CSV", use_container_width=True)
        if submitted and item_name.strip():
            final_amount = manual_total if manual_total > 0 else round(qty * unit_price, 2)
            new_row = {
                "Date": entry_date.strftime("%Y-%m-%d"),
                "Item": item_name.strip(),
                "Type": category,
                "Qty": qty,
                "Unit_Price": unit_price,
                "Amount": final_amount,
            }
            updated = pd.concat(
                [st.session_state.expenses_df, pd.DataFrame([new_row])],
                ignore_index=True,
            )
            st.session_state.expenses_df = save_csv(updated, EXPENSES_CSV, normalize_expenses)
            st.success(f"Saved {item_name.strip()} (ر.س. {final_amount:.2f}) to expenses.csv")

# 2. Filter & Summary KPIs
df = st.session_state.expenses_df.copy()
selected_types = st.multiselect("Filter by Category", CATEGORIES, default=CATEGORIES)
filtered_df = df[df["Type"].isin(selected_types)] if selected_types else df

total_spent = float(filtered_df["Amount"].sum()) if not filtered_df.empty else 0.0
roti_df = st.session_state.rotis_df.copy()
roti_df["Total_Rotis"] = roti_df["Subah"] + roti_df["Sham"]
total_rotis = int(roti_df["Total_Rotis"].sum())

m1, m2, m3 = st.columns(3)
m1.metric("Filtered Spend", f"ر.س. {total_spent:,.2f}")
m2.metric("Entries", len(filtered_df))
m3.metric("Total Rotis", total_rotis)

# 3. Tabs for Edit/Delete Expenses, Category Breakdown, and Roti Ledger
tab1, tab2, tab3 = st.tabs(["✏️ Edit / Delete Expenses", "📊 By Type", "🍞 Rotis"])

with tab1:
    st.caption("Edit cells directly or select row checkboxes on the left and press Delete/Backspace, then click Save Changes.")
    edited_expenses = st.data_editor(
        filtered_df,
        num_rows="dynamic",
        use_container_width=True,
        hide_index=True,
        column_config={
            "Date": st.column_config.TextColumn("Date"),
            "Item": st.column_config.TextColumn("Item"),
            "Type": st.column_config.SelectboxColumn("Type", options=CATEGORIES, required=True),
            "Qty": st.column_config.NumberColumn("Qty", min_value=0.0, step=0.5),
            "Unit_Price": st.column_config.NumberColumn("Unit Price", min_value=0.0, step=0.5, format="%.2f"),
            "Amount": st.column_config.NumberColumn("Amount", min_value=0.0, step=0.5, format="%.2f"),
        },
        key="expenses_editor",
    )

    recalc_auto = st.checkbox("Auto-recalculate Amount = Qty × Unit Price when saving", value=False)

    if st.button("💾 Save Expense Changes to CSV", use_container_width=True):
        working_edited = edited_expenses.copy()
        if recalc_auto:
            working_edited["Amount"] = (
                pd.to_numeric(working_edited["Qty"], errors="coerce").fillna(0.0)
                * pd.to_numeric(working_edited["Unit_Price"], errors="coerce").fillna(0.0)
            ).round(2)

        # Merge changes back into full dataset so filtered-out categories stay intact
        untouched = df[~df["Type"].isin(selected_types)] if selected_types else pd.DataFrame(columns=df.columns)
        merged = pd.concat([untouched, working_edited], ignore_index=True)
        merged = merged[merged["Item"].astype(str).str.strip() != ""]
        st.session_state.expenses_df = save_csv(merged, EXPENSES_CSV, normalize_expenses)
        st.success("expenses.csv updated.")
        st.rerun()

    csv_data = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Export Filtered CSV",
        data=csv_data,
        file_name="mess_expenses_filtered.csv",
        mime="text/csv",
        use_container_width=True,
    )

with tab2:
    if not filtered_df.empty:
        by_type = (
            filtered_df.groupby("Type", as_index=False)["Amount"]
            .sum()
            .sort_values("Amount", ascending=False)
        )
        st.bar_chart(by_type.set_index("Type"))
        st.dataframe(by_type, use_container_width=True, hide_index=True)
    else:
        st.info("No records match the current filter.")

with tab3:
    st.caption("Edit daily Subah/Sham rotis or add/delete rows, then save to rotis.csv.")
    edited_rotis = st.data_editor(
        st.session_state.rotis_df,
        num_rows="dynamic",
        use_container_width=True,
        hide_index=True,
        column_config={
            "Date": st.column_config.TextColumn("Date"),
            "Day": st.column_config.TextColumn("Day"),
            "Subah": st.column_config.NumberColumn("Subah", min_value=0, step=1),
            "Sham": st.column_config.NumberColumn("Sham", min_value=0, step=1),
        },
        key="rotis_editor",
    )

    if st.button("💾 Save Roti Changes to CSV", use_container_width=True):
        cleaned_rotis = edited_rotis[edited_rotis["Date"].astype(str).str.strip() != ""]
        st.session_state.rotis_df = save_csv(cleaned_rotis, ROTIS_CSV, normalize_rotis)
        st.success("rotis.csv updated.")
        st.rerun()

    calc_rotis = st.session_state.rotis_df.copy()
    calc_rotis["Total_Rotis"] = calc_rotis["Subah"] + calc_rotis["Sham"]
    roti_sum = int(calc_rotis["Total_Rotis"].sum())
    paid = st.number_input("Amount Already Paid (ر.س.)", min_value=0.0, value=100.0, step=5.0)
    roti_rate = st.number_input("Rate per Roti (ر.س.)", min_value=0.0, value=1.75, step=0.25)
    roti_bill = roti_sum * roti_rate
    balance = paid - roti_bill
    st.write(
        f"**Total Rotis:** {roti_sum} | **Calculated Roti Cost:** ر.س. {roti_bill:.2f} | "
        f"**Paid:** ر.س. {paid:.2f} | **Balance:** ر.س. {balance:.2f}"
    )
