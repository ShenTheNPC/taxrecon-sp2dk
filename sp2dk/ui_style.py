import streamlit as st
import os
import base64

def get_base64_image(image_path):
    if os.path.exists(image_path):
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode()
    return ""

def terapkan_desain_web(judul_app="TaxRecon", subjudul_app="SP2DK Tracking & Monitoring (Beta v0.1)", tampilkan_sidebar=True):
    logo_b64 = get_base64_image("assets/logo.png")
    logo_html = f'<img src="data:image/png;base64,{logo_b64}" alt="Logo" style="height: 40px; margin-right: 12px;">' if logo_b64 else "⚖️"
    css_sidebar = """
        section[data-testid="stSidebar"] { display: none !important; }
    """ if not tampilkan_sidebar else """
        [data-testid="stSidebarCollapseButton"],
        [data-testid="collapsedControl"] {
            display: none !important;
        }
        section[data-testid="stSidebar"] {
            background-color: #0F294A;
            padding-top: 70px !important;
            min-width: 240px !important;
            transform: none !important;
            visibility: visible !important;
        }
        section[data-testid="stSidebar"] * {
            color: #F8FAFC !important;
        }
    """
    st.markdown(f"""
        <style>
        /* Kunci Sidebar agar selalu tampil & sembunyikan tombol tutupnya */
        [data-testid="stSidebarCollapseButton"],
        [data-testid="collapsedControl"] {{
            display: none !important;
        }}

        section[data-testid="stSidebar"] {{
            background-color: #0F294A;
            padding-top: 65px !important;
            min-width: 240px !important;
            transform: none !important;
            visibility: visible !important;
        }}
        /* 1. Latar belakang utama */
        .stApp {{
            background-color: #F4F7FA;
        }}
        
        /* 2. Sembunyikan header & footer bawaan Streamlit */
        #MainMenu {{visibility: hidden;}}
        footer {{visibility: hidden;}}
        .stDeployButton {{display: none;}}
        header[data-testid="stHeader"] {{
            background-color: transparent;
        }}

        /* 3. Top Navbar Penuh di Paling Atas (Sisi Kiri) */
        .custom-navbar {{
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 60px;
            background-color: #0F294A; /* Navy Korporat */
            border-bottom: 2px solid #1E4976;
            display: flex;
            align-items: center;
            padding: 0 28px;
            z-index: 999999;
            box-shadow: 0 2px 8px rgba(0,0,0,0.12);
        }}
        .navbar-brand {{
            font-size: 1.25rem;
            font-weight: 800;
            color: #FFFFFF;
            letter-spacing: 0.5px;
            margin-right: 12px;
        }}
        .navbar-sub {{
            font-size: 0.85rem;
            color: #93C5FD;
            border-left: 1px solid #334155;
            padding-left: 12px;
        }}

        /* 4. Geser konten utama & sidebar ke bawah agar tidak tertimpa Navbar */
        .block-container {{
            padding-top: 85px !important;
        }}
        section[data-testid="stSidebar"] {{
            background-color: #0F294A;
            padding-top: 60px !important;
        }}
        section[data-testid="stSidebar"] * {{
            color: #F8FAFC !important;
        }}

        /* 5. Desain Kartu & KPI */
        div[data-testid="stVerticalBlockBorderWrapper"] {{
            background-color: #FFFFFF;
            border-radius: 12px;
            border: 1px solid #E2E8F0;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
            padding: 16px;
        }}
        div[data-testid="stMetric"] {{
            background-color: #FFFFFF;
            padding: 16px 20px;
            border-radius: 12px;
            border-left: 5px solid #0F294A;
            box-shadow: 0 2px 5px rgba(0,0,0,0.04);
        }}
        </style>

        <!-- Render Top Navbar -->
        <div class="custom-navbar">
            <span class="navbar-brand">{logo_html}{judul_app}</span>
            <span class="navbar-sub">{subjudul_app}</span>
        </div>
    """, unsafe_allow_html=True)

    if tampilkan_sidebar:
        with st.sidebar:
            st.markdown("### 🧭 Navigasi Menu")
            st.page_link("app.py", label="Homepage")
            st.page_link("pages/timeline_tracking.py", label="Timeline Tracking")
            st.page_link("pages/input_&_check.py", label="Input & Check SP2DK")
            st.page_link("pages/backup_restore.py", label="Backup & Restore")

def tampilkan_header_web(judul, subjudul, badge="PORTAL KONSULTAN PAJAK"):
    st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, #0F294A 0%, #1E4976 100%);
            padding: 28px 32px;
            border-radius: 14px;
            margin-bottom: 24px;
            box-shadow: 0 4px 14px rgba(15, 41, 74, 0.15);
            border-left: 6px solid #38BDF8;
        ">
            <span style="
                background-color: rgba(255, 255, 255, 0.15);
                color: #E0F2FE;
                padding: 4px 10px;
                border-radius: 6px;
                font-size: 0.75rem;
                font-weight: 600;
                letter-spacing: 0.8px;
            ">{badge}</span>
            <h1 style="
                margin: 12px 0 6px 0;
                font-size: 1.8rem;
                font-weight: 700;
                color: #FFFFFF;
            ">{judul}</h1>
            <p style="
                margin: 0;
                font-size: 0.95rem;
                color: #CBD5E1;
            ">{subjudul}</p>
        </div>
    """, unsafe_allow_html=True)