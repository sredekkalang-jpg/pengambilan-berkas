import streamlit as st
import sqlite3
import bcrypt
import pandas as pd
import cv2
from pyzbar.pyzbar import decode
from PIL import Image
from datetime import datetime

# =================================
# PAGE CONFIG
# =================================
st.set_page_config(
    page_title="Pengambilan Berkas",
    page_icon="📄",
    layout="wide"
)

# =================================
# CUSTOM CSS
# =================================
st.markdown("""
<style>
.main{
    background-color:#f5f7fb;
}
.block-container{
    padding-top:1rem;
}
div[data-testid="metric-container"]{
    background:white;
    border:1px solid #dce3f0;
    padding:20px;
    border-radius:18px;
    box-shadow:0 4px 12px rgba(0,0,0,0.08);
}
.stButton>button{
    width:100%;
    height:45px;
    border-radius:10px;
    background:#0d6efd;
    color:white;
    font-weight:bold;
}
</style>
""", unsafe_allow_html=True)

# =================================
# DATABASE
# =================================
def db():
    return sqlite3.connect(
        "users.db",
        check_same_thread=False
    )

conn = db()
cur = conn.cursor()

# =================================
# LOGIN
# =================================
def login(username, password):

    cur.execute(
        "SELECT password FROM users WHERE username=?",
        (username,)
    )

    user = cur.fetchone()

    if user:
        return bcrypt.checkpw(
            password.encode(),
            user[0].encode()
        )

    return False


# =================================
# SAVE DATA
# =================================
def save_scan(
    nama,
    nim,
    prodi,
    pelayanan,
    petugas,
    status
):

    waktu = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    cur.execute("""
        INSERT INTO scans
        (nama,nim,prodi,pelayanan,petugas,status,waktu)
        VALUES(?,?,?,?,?,?,?)
    """,
    (
        nama,
        nim,
        prodi,
        pelayanan,
        petugas,
        status,
        waktu
    ))

    conn.commit()


# =================================
# DELETE
# =================================
def delete_scan(id):
    cur.execute(
        "DELETE FROM scans WHERE id=?",
        (id,)
    )
    conn.commit()


def delete_all():
    cur.execute("DELETE FROM scans")
    conn.commit()


# =================================
# PARSE QR
# =================================
def parse_qr(text, petugas, status):

    try:
        nama,nim,prodi,pelayanan = text.split("|")

        save_scan(
            nama,
            nim,
            prodi,
            pelayanan,
            petugas,
            status
        )

        st.success("✅ Scan Berhasil")

        c1,c2 = st.columns(2)

        with c1:
            st.info(f"Nama : {nama}")
            st.info(f"NIM : {nim}")

        with c2:
            st.info(f"Prodi : {prodi}")
            st.info(f"Pelayanan : {pelayanan}")

    except:
        st.error(
            "Format salah!\nGunakan:\nNAMA|NIM|PRODI|PELAYANAN"
        )


# =================================
# SESSION
# =================================
if "login" not in st.session_state:
    st.session_state.login=False


# =================================
# LOGIN PAGE
# =================================
if not st.session_state.login:

    st.title("🔐 LOGIN PETUGAS")

    user = st.text_input("Username")
    pw = st.text_input(
        "Password",
        type="password"
    )

    if st.button("LOGIN"):

        if login(user,pw):
            st.session_state.login=True
            st.rerun()
        else:
            st.error("Login gagal")


# =================================
# MAIN APP
# =================================
else:

    st.sidebar.image(
        "https://img.icons8.com/color/96/document--v1.png",
        width=80
    )

    st.sidebar.title("Menu")

    menu = st.sidebar.radio(
        "Pilih",
        [
            "Scanner",
            "Dashboard",
            "Logout"
        ]
    )

    # =========================
    # LOGOUT
    # =========================
    if menu=="Logout":
        st.session_state.login=False
        st.rerun()


    # =========================
    # SCANNER
    # =========================
    if menu=="Scanner":

        st.title("📷 Scanner Pengambilan Berkas")

        petugas = st.selectbox(
            "Nama Petugas",
            [
                "Ikinta Winanto",
                "Gatot Edy Susanto"
            ]
        )

        status = st.selectbox(
            "Status Pengambilan",
            [
                "Diambil Sendiri",
                "Diwakilkan"
            ]
        )

        metode = st.radio(
            "Metode Scan",
            [
                "Upload Gambar",
                "Kamera Laptop",
                "Kamera HP (IP Webcam)"
            ]
        )

        # ---------------------
        # upload
        # ---------------------
        if metode=="Upload Gambar":

            file = st.file_uploader(
                "Upload QR",
                type=["png","jpg","jpeg"]
            )

            if file:

                img = Image.open(file)
                result = decode(img)

                if result:
                    text=result[0].data.decode()
                    parse_qr(
                        text,
                        petugas,
                        status
                    )
                else:
                    st.warning(
                        "QR tidak ditemukan"
                    )

        # ---------------------
        # laptop
        # ---------------------
        elif metode=="Kamera Laptop":

            img = st.camera_input(
                "Scan dengan webcam laptop"
            )

            if img:

                image = Image.open(img)
                result = decode(image)

                if result:
                    text=result[0].data.decode()

                    parse_qr(
                        text,
                        petugas,
                        status
                    )

        # ---------------------
        # hp
        # ---------------------
        elif metode=="Kamera HP (IP Webcam)":

            st.info("""
1. buka IP Webcam di HP
2. klik Start Server
3. isi URL:
http://IP_HP:8080/video
            """)

            ip = st.text_input(
                "URL HP",
                "http://10.10.13.142:8080/video"
            )

            if st.button("Mulai Scan HP"):

                cap = cv2.VideoCapture(ip)

                cap.set(
                    cv2.CAP_PROP_FRAME_WIDTH,
                    1280
                )

                cap.set(
                    cv2.CAP_PROP_FRAME_HEIGHT,
                    720
                )

                frame_box = st.empty()

                frame_count = 0

                while True:

                    ret, frame = cap.read()

                    if not ret:
                        st.error(
                            "Tidak bisa konek ke HP"
                        )
                        break

                    rgb = cv2.cvtColor(
                        frame,
                        cv2.COLOR_BGR2RGB
                    )

                    frame_box.image(
                        rgb,
                        channels="RGB"
                    )

                    gray = cv2.cvtColor(
                        frame,
                        cv2.COLOR_BGR2GRAY
                    )

                    gray = cv2.GaussianBlur(
                        gray,
                        (3,3),
                        0
                    )

                    frame_count += 1

                    if frame_count % 3 == 0:
                        result = decode(gray)
                    else:
                        result = []

                    if result:

                        text=result[0].data.decode()

                        parse_qr(
                            text,
                            petugas,
                            status
                        )

                        cap.release()
                        break


    # =========================
    # DASHBOARD
    # =========================
    if menu=="Dashboard":

        st.title("📊 Dashboard Pengambilan Berkas")

        df = pd.read_sql_query(
            "SELECT * FROM scans",
            conn
        )

        if len(df)==0:
            st.warning("Belum ada data")

        else:

            today = datetime.now().strftime("%Y-%m-%d")
            month = datetime.now().strftime("%Y-%m")

            total = len(df)

            hari_ini = len(
                df[df["waktu"].str.contains(today)]
            )

            bulan_ini = len(
                df[df["waktu"].str.contains(month)]
            )

            wakil = len(
                df[df["status"]=="Diwakilkan"]
            )

            c1,c2,c3,c4 = st.columns(4)

            c1.metric("Total", total)
            c2.metric("Hari Ini", hari_ini)
            c3.metric("Bulan Ini", bulan_ini)
            c4.metric("Diwakilkan", wakil)

            st.markdown("---")

            if st.button("🗑 Hapus Semua Data"):
                delete_all()
                st.success("Semua data dihapus")
                st.rerun()

            st.markdown("### Data Pengambilan")

            for i,row in df.iterrows():

                col1,col2,col3,col4,col5,col6,col7,col8 = st.columns(
                    [1.5,1.5,1.5,1.5,1.5,1.5,2,1]
                )

                col1.write(row["nama"])
                col2.write(row["nim"])
                col3.write(row["prodi"])
                col4.write(row["pelayanan"])
                col5.write(row["petugas"])
                col6.write(row["status"])
                col7.write(row["waktu"])

                if col8.button(
                    "❌",
                    key=row["id"]
                ):
                    delete_scan(row["id"])
                    st.success("Data dihapus")
                    st.rerun()

            st.markdown("---")

            csv = df.to_csv(
                index=False
            ).encode()

            st.download_button(
                "⬇ Download CSV",
                csv,
                "laporan.csv"
            )