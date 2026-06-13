import streamlit as st
from pathlib import Path
from datetime import datetime
import os
import json

from src.sql_reader import read_sql_file, detect_source_dialect
from src.sql_translator import translate_sql
from src.validator import validate_sql, detect_unsupported_functions
from src.llm_agent import analyze_with_llm
from src.report_generator import generate_markdown_report, write_unresolved_issues
from src.database import init_db, insert_record, fetch_all

OUTPUT_DIR = Path("outputs")
TRANSLATED_DIR = OUTPUT_DIR / "translated_sql"
REPORT_PATH = OUTPUT_DIR / "migration_report.md"
ISSUES_PATH = OUTPUT_DIR / "unresolved_issues.json"
DB_PATH = Path("migration_history.db")

for p in (OUTPUT_DIR, TRANSLATED_DIR):
    p.mkdir(parents=True, exist_ok=True)

init_db(DB_PATH)

st.set_page_config(
    page_title="ETL SQL Translator",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={"About": "Professional SQL Dialect Translator"},
)

# Premium Interview-Ready Dark Mode Theme
st.markdown("""
<style>
    :root {
        --primary: #00D9FF;
        --secondary: #6C5CE7;
        --accent: #FF006E;
        --success: #00B894;
        --warning: #FDCB6E;
        --danger: #E84393;
        --dark-1: #0A0E14;
        --dark-2: #1a1f2e;
        --dark-3: #242d3d;
        --border: #2a3f5f;
        --text-1: #E8EAED;
        --text-2: #B0B3B8;
        --text-3: #9AA0A6;
    }

    * { transition: all 0.2s ease; }

    /* Main Background */
    .main {
        background: linear-gradient(135deg, #0A0E14 0%, #141929 50%, #0A0E14 100%);
        background-attachment: fixed;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, rgba(10, 14, 20, 0.95) 0%, rgba(20, 25, 41, 0.95) 100%);
        border-right: 2px solid rgba(0, 217, 255, 0.1);
        box-shadow: 2px 0 20px rgba(0, 0, 0, 0.5);
    }

    /* Container */
    .block-container {
        padding: 2rem 3rem;
    }

    /* Premium Header */
    .premium-header {
        background: linear-gradient(135deg, rgba(0, 217, 255, 0.1) 0%, rgba(108, 92, 231, 0.1) 100%);
        border: 2px solid rgba(0, 217, 255, 0.2);
        border-radius: 16px;
        padding: 32px;
        margin-bottom: 32px;
        box-shadow: 0 20px 60px rgba(0, 217, 255, 0.05), inset 0 1px 0 rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
    }

    /* Typography */
    h1 {
        background: linear-gradient(135deg, #00D9FF 0%, #6C5CE7 50%, #00D9FF 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-weight: 800;
        font-size: 48px;
        margin: 0;
        letter-spacing: -1px;
    }

    h2 {
        color: #E8EAED;
        font-weight: 700;
        font-size: 28px;
        letter-spacing: -0.5px;
        margin: 24px 0 16px 0;
    }

    h3 {
        color: #B0B3B8;
        font-weight: 600;
        font-size: 18px;
        letter-spacing: -0.3px;
    }

    p, span, label {
        color: #B0B3B8;
        line-height: 1.6;
    }

    /* Metric Cards */
    .stMetric {
        background: linear-gradient(135deg, #1a2332 0%, #1f2937 100%);
        border: 1px solid rgba(0, 217, 255, 0.15);
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 8px 32px rgba(0, 217, 255, 0.08), inset 0 1px 0 rgba(255, 255, 255, 0.05);
        position: relative;
        overflow: hidden;
    }

    .stMetric::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 2px;
        background: linear-gradient(90deg, transparent, #00D9FF, transparent);
    }

    .stMetric:hover {
        border-color: rgba(0, 217, 255, 0.4);
        box-shadow: 0 12px 48px rgba(0, 217, 255, 0.15), inset 0 1px 0 rgba(255, 255, 255, 0.1);
        transform: translateY(-4px);
    }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #00D9FF 0%, #0099FF 100%);
        color: #0A0E14;
        border: none;
        border-radius: 12px;
        padding: 14px 40px;
        font-weight: 700;
        font-size: 15px;
        letter-spacing: 0.5px;
        box-shadow: 0 8px 24px rgba(0, 217, 255, 0.3), inset 0 1px 0 rgba(255, 255, 255, 0.3);
        position: relative;
        overflow: hidden;
        text-transform: uppercase;
    }

    .stButton > button::before {
        content: '';
        position: absolute;
        top: 50%;
        left: 50%;
        width: 0;
        height: 0;
        border-radius: 50%;
        background: rgba(255, 255, 255, 0.3);
        transform: translate(-50%, -50%);
        transition: width 0.6s, height 0.6s;
    }

    .stButton > button:hover::before {
        width: 300px;
        height: 300px;
    }

    .stButton > button:hover {
        box-shadow: 0 12px 40px rgba(0, 217, 255, 0.5);
        transform: translateY(-2px);
    }

    /* Input Fields */
    .stTextInput > div > div > input,
    .stSelectbox > div > div > select,
    .stNumberInput > div > div > input,
    .stFileUploader > div {
        background: #1a1f2e !important;
        border: 2px solid #2a3f5f !important;
        border-radius: 12px !important;
        color: #E8EAED !important;
        padding: 14px 16px !important;
        font-size: 14px !important;
        transition: all 0.3s ease !important;
    }

    .stTextInput > div > div > input:focus,
    .stSelectbox > div > div > select:focus,
    .stNumberInput > div > div > input:focus {
        border-color: #00D9FF !important;
        box-shadow: 0 0 0 3px rgba(0, 217, 255, 0.15), inset 0 0 0 1px rgba(0, 217, 255, 0.1) !important;
    }

    /* Code Blocks */
    .stCodeBlock {
        background: #0a0e14 !important;
        border: 1px solid #2a3f5f !important;
        border-radius: 12px !important;
        box-shadow: inset 0 2px 8px rgba(0, 0, 0, 0.5) !important;
    }

    code {
        background: rgba(0, 217, 255, 0.1) !important;
        color: #00D9FF !important;
        padding: 2px 6px !important;
        border-radius: 4px !important;
        font-size: 12px !important;
    }

    /* Tables */
    .stDataFrame {
        background: #1a1f2e !important;
        border: 1px solid #2a3f5f !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.3) !important;
    }

    /* Status Messages */
    .stSuccess {
        background: linear-gradient(135deg, rgba(0, 184, 148, 0.1) 0%, rgba(0, 184, 148, 0.05) 100%) !important;
        border: 2px solid #00B894 !important;
        border-radius: 12px !important;
        padding: 16px !important;
        color: #00D9FF !important;
    }

    .stError {
        background: linear-gradient(135deg, rgba(232, 67, 147, 0.1) 0%, rgba(232, 67, 147, 0.05) 100%) !important;
        border: 2px solid #E84393 !important;
        border-radius: 12px !important;
        padding: 16px !important;
        color: #FF006E !important;
    }

    .stWarning {
        background: linear-gradient(135deg, rgba(253, 203, 110, 0.1) 0%, rgba(253, 203, 110, 0.05) 100%) !important;
        border: 2px solid #FDCB6E !important;
        border-radius: 12px !important;
        padding: 16px !important;
        color: #FDCB6E !important;
    }

    .stInfo {
        background: linear-gradient(135deg, rgba(0, 217, 255, 0.1) 0%, rgba(108, 92, 231, 0.1) 100%) !important;
        border: 2px solid rgba(0, 217, 255, 0.4) !important;
        border-radius: 12px !important;
        padding: 16px !important;
        color: #00D9FF !important;
    }

    /* Expandable Sections */
    .streamlit-expanderHeader {
        background: linear-gradient(135deg, #1a2332 0%, #1f2937 100%) !important;
        border-radius: 12px !important;
        border: 1px solid #2a3f5f !important;
    }

    .streamlit-expanderHeader:hover {
        background: linear-gradient(135deg, #1f2937 0%, #242d3d 100%) !important;
        border-color: #00D9FF !important;
    }

    /* Divider */
    hr {
        border: none;
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(0, 217, 255, 0.3), transparent);
        margin: 24px 0;
    }

    /* Progress Bar */
    .stProgress > div > div {
        background: linear-gradient(90deg, #00D9FF 0%, #6C5CE7 100%) !important;
        border-radius: 10px !important;
        box-shadow: 0 4px 15px rgba(0, 217, 255, 0.3) !important;
    }

    /* Sidebar Navigation */
    [data-testid="stSidebar"] label {
        color: #00D9FF !important;
        font-weight: 700 !important;
        font-size: 14px !important;
        letter-spacing: 0.5px !important;
        text-transform: uppercase !important;
    }

    /* Radio Buttons */
    [data-testid="stRadio"] {
        color: #B0B3B8 !important;
    }

    [data-testid="stRadio"] input + span {
        color: #B0B3B8 !important;
    }

    [data-testid="stRadio"] input:checked + span {
        color: #00D9FF !important;
    }

    /* Download Button */
    .stDownloadButton > button {
        background: linear-gradient(135deg, #6C5CE7 0%, #00D9FF 100%) !important;
        box-shadow: 0 8px 24px rgba(108, 92, 231, 0.3) !important;
    }

    .stDownloadButton > button:hover {
        box-shadow: 0 12px 40px rgba(108, 92, 231, 0.5) !important;
    }

    /* Scroll Bar */
    ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }

    ::-webkit-scrollbar-track {
        background: #1a1f2e;
    }

    ::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg, #00D9FF, #6C5CE7);
        border-radius: 5px;
    }

    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(180deg, #6C5CE7, #00D9FF);
    }
</style>
""", unsafe_allow_html=True)

st.sidebar.title("ETL SQL Translator")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Translate"],
    horizontal=False,
)

if page == "Dashboard":
    # Professional Header
    st.markdown("""
    <div class="premium-header">
        <h1>Migration Dashboard</h1>
        <p style="margin: 12px 0 0 0; color: #B0B3B8; font-size: 16px;">Real-time SQL translation analytics and migration history</p>
    </div>
    """, unsafe_allow_html=True)

    records = fetch_all(DB_PATH)
    total = len(records)
    successful = sum(1 for r in records if r.get("status") == "success")
    failed = sum(1 for r in records if r.get("status") == "failed")
    partial = sum(1 for r in records if r.get("status") == "partial")
    manual = sum(1 for r in records if r.get("issues_found"))

    # Premium KPI Metrics
    st.markdown("### Key Performance Indicators")
    col1, col2, col3, col4 = st.columns(4, gap="large")
    
    with col1:
        st.metric(
            label="Total Migrations",
            value=total,
            delta=f"+{total}" if total > 0 else "0",
            delta_color="normal"
        )
    with col2:
        success_pct = round((successful / total * 100)) if total > 0 else 0
        st.metric(
            label="Successful",
            value=successful,
            delta=f"{success_pct}%",
            delta_color="normal"
        )
    with col3:
        fail_pct = round((failed / total * 100)) if total > 0 else 0
        st.metric(
            label="Failed",
            value=failed,
            delta=f"{fail_pct}%",
            delta_color="inverse"
        )
    with col4:
        st.metric(
            label="Manual Fixes Required",
            value=manual,
            delta=f"+{manual}" if manual > 0 else "0"
        )

    st.markdown("---")

    # Migration History
    st.markdown("### Migration History")
    if records:
        display_records = []
        for idx, r in enumerate(records, 1):
            status_badge = {
                "success": "SUCCESS",
                "failed": "FAILED",
                "partial": "PARTIAL"
            }.get(r.get("status"), "UNKNOWN")
            
            display_records.append({
                "#": idx,
                "File": r.get("file_name"),
                "Source": r.get("source_dialect", "N/A").upper(),
                "Target": r.get("target_dialect", "N/A").upper(),
                "Status": status_badge,
                "Issues": len(r.get("issues_found", [])),
                "Time": r.get("timestamp")[:19] if r.get("timestamp") else "N/A",
            })
        
        st.dataframe(
            display_records,
            use_container_width=True,
            hide_index=True,
            column_config={
                "#": st.column_config.NumberColumn("#", width=40),
                "File": st.column_config.TextColumn("File", width=150),
                "Source": st.column_config.TextColumn("Source", width=80),
                "Target": st.column_config.TextColumn("Target", width=80),
                "Status": st.column_config.TextColumn("Status", width=60),
                "Issues": st.column_config.NumberColumn("Issues", width=60),
                "Time": st.column_config.TextColumn("Time", width=150),
            }
        )
    else:
        st.info("No migrations recorded yet. Start by uploading SQL files in the Translate page.")

    st.markdown("---")

    # Statistics Summary
    col_stats1, col_stats2 = st.columns(2)
    with col_stats1:
        st.markdown("### Success Rate Analysis")
        if total > 0:
            st.markdown(f"""
            - **Success Rate:** {round((successful/total*100), 1)}%
            - **Total Processed:** {total} files
            - **Successful:** {successful} files
            - **Failed:** {failed} files
            - **Partial:** {partial} files
            """)
        else:
            st.info("No data available yet")

    with col_stats2:
        st.markdown("### Quality Metrics")
        if total > 0:
            avg_issues = round(sum(len(r.get("issues_found", [])) for r in records) / total, 2)
            st.markdown(f"""
            - **Avg Issues/File:** {avg_issues}
            - **Total Issues Found:** {sum(len(r.get('issues_found', [])) for r in records)}
            - **Files Needing Fixes:** {manual} ({round((manual/total*100), 1)}%)
            - **Clean Translations:** {successful} ({round((successful/total*100), 1)}%)
            """)
        else:
            st.info("No data available yet")

    st.markdown("---")

    # Download Section
    st.markdown("### Download Reports")
    col_down1, col_down2 = st.columns(2)
    
    with col_down1:
        if REPORT_PATH.exists():
            with open(REPORT_PATH, "r", encoding="utf-8") as f:
                report_data = f.read()
            st.download_button(
                "Migration Report (Markdown)",
                data=report_data,
                file_name=REPORT_PATH.name,
                mime="text/markdown",
                use_container_width=True
            )
        else:
            st.info("No migration report yet")

    with col_down2:
        if ISSUES_PATH.exists():
            issues_data = ISSUES_PATH.read_text(encoding="utf-8")
            st.download_button(
                "Issues Summary (JSON)",
                data=issues_data,
                file_name=ISSUES_PATH.name,
                mime="application/json",
                use_container_width=True
            )
        else:
            st.info("No issues recorded")

if page == "Translate":
    # Professional Header
    st.markdown("""
    <div class="premium-header">
        <h1>SQL Translator Studio</h1>
        <p style="margin: 12px 0 0 0; color: #B0B3B8; font-size: 16px;">Transform SQL queries across database dialects with AI-powered precision</p>
    </div>
    """, unsafe_allow_html=True)

    # Input Section
    st.markdown("### Upload & Configure")
    
    col_input1, col_input2 = st.columns([2, 1], gap="large")
    
    with col_input1:
        st.markdown("**Upload SQL Files**")
        uploaded = st.file_uploader(
            "Select SQL files for translation",
            accept_multiple_files=True,
            type=["sql"],
            help="Upload one or multiple SQL files for batch translation"
        )
        
        if uploaded:
            st.success(f"{len(uploaded)} file(s) selected")
            for uf in uploaded:
                st.caption(f"{uf.name}")

    with col_input2:
        st.markdown("**File Info**")
        if uploaded:
            st.metric("Files Ready", len(uploaded))
            total_size = sum(uf.size for uf in uploaded)
            st.metric("Total Size", f"{total_size/1024:.1f} KB")
        else:
            st.info("No files yet")

    st.markdown("---")

    # Translation Config
    st.markdown("### Translation Settings")
    
    col_src, col_tgt, col_opts = st.columns(3, gap="large")
    
    with col_src:
        st.markdown("**Source Dialect**")
        source_opt = st.selectbox(
            "Select source database type",
            ["auto-detect", "mysql", "postgres", "sqlite"],
            key="source",
            help="Leave as auto-detect for automatic dialect recognition"
        ).replace("auto-detect", "auto")

    with col_tgt:
        st.markdown("**Target Dialect**")
        target = st.selectbox(
            "Select target database type",
            ["postgres", "mysql", "sqlite"],
            index=0,
            key="target"
        )

    with col_opts:
        st.markdown("**Options**")
        validate_output = st.checkbox("Validate Output", value=True, help="Validate translated SQL")

    st.markdown("---")

    # Execute Section
    st.markdown("### Execute Translation")
    
    execute_col1, execute_col2 = st.columns([3, 1])
    
    with execute_col1:
        execute = st.button(
            "START TRANSLATION",
            use_container_width=True,
            help="Begin SQL translation process"
        )

    if execute:
        if not uploaded:
            st.error("Please upload at least one SQL file")
        else:
            st.markdown("---")
            st.markdown("### Translation Results")
            
            records = []
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            for idx, up in enumerate(uploaded):
                progress = (idx) / len(uploaded)
                progress_bar.progress(progress)
                status_text.info(f"Processing: {up.name} ({idx + 1}/{len(uploaded)})")

                try:
                    content = up.getvalue().decode("utf-8")
                except Exception:
                    content = up.getvalue().decode("latin-1")
                
                detected = source_opt if source_opt != "auto" else detect_source_dialect(content)
                
                try:
                    translated, warnings = translate_sql(content, detected, target)
                except Exception as e:
                    status_text.error(f"Translation failed: {up.name}")
                    record = {
                        "file_name": up.name,
                        "source_dialect": detected,
                        "target_dialect": target,
                        "status": "failed",
                        "timestamp": datetime.utcnow().isoformat(),
                        "issues_found": [str(e)],
                    }
                    insert_record(record, DB_PATH)
                    records.append(record)
                    continue

                valid, errors = validate_sql(translated, target) if validate_output else (True, [])
                unsupported = detect_unsupported_functions(translated)
                ai_result = analyze_with_llm(translated, detected, target)

                out_file = TRANSLATED_DIR / f"{Path(up.name).stem}_{target}.sql"
                out_file.write_text(translated, encoding="utf-8")

                status_type = "success" if valid and not unsupported and not ai_result.get("issues") else "partial"
                issues = errors + unsupported + (ai_result.get("issues") or [])

                record = {
                    "file_name": up.name,
                    "source_dialect": detected,
                    "target_dialect": target,
                    "status": status_type,
                    "timestamp": datetime.utcnow().isoformat(),
                    "issues_found": issues,
                }
                insert_record(record, DB_PATH)
                records.append(record)

                progress_bar.progress(min((idx + 1) / len(uploaded), 1.0))

                # Result Card
                status_badge = "SUCCESS" if status_type == "success" else "REVIEW REQUIRED"
                
                with st.expander(f"{status_badge} — {up.name} to {target.upper()}", expanded=(idx == 0)):
                    # Side-by-side comparison
                    col_left, col_right = st.columns(2, gap="large")
                    
                    with col_left:
                        st.markdown("#### Original SQL")
                        st.code(content, language="sql")
                    
                    with col_right:
                        st.markdown("#### Translated SQL")
                        st.code(translated, language="sql")
                        st.download_button(
                            "Download SQL",
                            data=translated,
                            file_name=f"{Path(up.name).stem}_{target}.sql",
                            use_container_width=True
                        )
                    
                    # Validation Results
                    st.markdown("#### Validation Results")
                    col_v1, col_v2 = st.columns(2)
                    
                    with col_v1:
                        if valid:
                            st.success("SQL parsing successful")
                        else:
                            st.error("Validation errors:\n" + "\n".join(f"- {e}" for e in errors))
                    
                    with col_v2:
                        if unsupported:
                            st.warning(f"Unsupported: {', '.join(unsupported)}")
                        else:
                            st.success("All functions supported")
                    
                    # AI Analysis
                    st.markdown("#### AI Analysis")
                    with st.expander("View Detailed Analysis"):
                        for key, val in ai_result.items():
                            st.write(f"**{key.replace('_', ' ').title()}:** {val}")

            progress_bar.progress(1.0)
            status_text.success(f"Translation complete — Processed {len(uploaded)} file(s)")

            # Generate Reports
            generate_markdown_report(records, REPORT_PATH)
            write_unresolved_issues(records, ISSUES_PATH)

            st.markdown("---")
            st.markdown("### Download Generated Reports")
            
            col_final1, col_final2 = st.columns(2, gap="large")
            
            with col_final1:
                st.download_button(
                    "Translation Report",
                    data=REPORT_PATH.read_text(encoding="utf-8"),
                    file_name=REPORT_PATH.name,
                    mime="text/markdown",
                    use_container_width=True
                )
            
            with col_final2:
                st.download_button(
                    "Issues Summary",
                    data=ISSUES_PATH.read_text(encoding="utf-8"),
                    file_name=ISSUES_PATH.name,
                    mime="application/json",
                    use_container_width=True
                )
