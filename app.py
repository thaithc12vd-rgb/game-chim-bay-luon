import streamlit as st
import pandas as pd
from datetime import datetime
import json

# THIẾT LẬP TRANG
st.set_page_config(page_title="Game Giáo Dục Vĩnh Điều", layout="centered")

# Hàm khởi tạo dữ liệu vĩnh viễn (Lưu vào file json trên GitHub của bạn)
def load_data():
    try:
        with open('data.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return {"quizzes": {}, "hd": "Chưa có hướng dẫn", "luat": "Chưa có luật chơi"}

def save_data(data):
    with open('data.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

db = load_data()

# GIAO DIỆN CHÍNH
st.title("🐦 HÀNH TRÌNH CHÚ CHIM")

menu = ["Học sinh chơi", "Quản trị viên"]
choice = st.sidebar.selectbox("Cổng vào", menu)

# --- PHẦN QUẢN TRỊ ---
if choice == "Quản trị viên":
    st.header("HỆ THỐNG QUẢN TRỊ")
    
    # Nhập câu hỏi
    st.subheader("1. Thêm bộ câu hỏi mới")
    quiz_name = st.text_input("Tên mã số bộ câu hỏi (Ví dụ: TOAN10)")
    q_text = st.text_area("Nhập danh sách câu hỏi (Định dạng: Câu hỏi|A|B|C|D|Số đáp án đúng)")
    
    if st.button("LƯU BỘ CÂU HỎI VĨNH VIỄN"):
        if quiz_name and q_text:
            lines = q_text.split('\n')
            new_quiz = []
            for line in lines:
                p = line.split('|')
                if len(p) == 6:
                    new_quiz.append({"q": p[0], "a": [p[1], p[2], p[3], p[4]], "ok": int(p[5])-1})
            db["quizzes"][quiz_name] = new_quiz
            save_data(db)
            st.success(f"Đã lưu vĩnh viễn bộ: {quiz_name}")

    st.divider()
    # Nhập hướng dẫn & Luật
    st.subheader("2. Cài đặt Hướng dẫn & Luật chơi")
    new_hd = st.text_input("Nội dung Hướng dẫn", db.get("hd", ""))
    new_luat = st.text_input("Nội dung Luật chơi", db.get("luat", ""))
    if st.button("CẬP NHẬT HỆ THỐNG"):
        db["hd"] = new_hd
        db["luat"] = new_luat
        save_data(db)
        st.success("Đã cập nhật thành công!")

# --- PHẦN HỌC SINH ---
else:
    if 'score' not in st.session_state:
        st.session_state.score = 0
    if 'step' not in st.session_state:
        st.session_state.step = 0
    if 'playing' not in st.session_state:
        st.session_state.playing = False

    # Màn hình nhập thông tin
    if not st.session_state.playing:
        st.subheader("CHÀO MỪNG EM ĐẾN VỚI TRÒ CHƠI")
        name = st.text_input("Nhập họ và tên của em:")
        code = st.text_input("Nhập mã số câu hỏi:")
        
        birds = ["🐦","🐤","🐧","🕊️","🦅","🦆","🦉","🦜","🐣","🐔"]
        char = st.select_slider("Chọn nhân vật của em:", options=birds)
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("HƯỚNG DẪN"): st.info(db["hd"])
        with col2:
            if st.button("LUẬT CHƠI"): st.info(db["luat"])

        if st.button("BẮT ĐẦU HÀNH TRÌNH"):
            if name and code in db["quizzes"]:
                st.session_state.st_name = name
                st.session_state.quiz = db["quizzes"][code]
                st.session_state.playing = True
                st.session_state.char = char
                st.rerun()
            else:
                st.error("Vui lòng nhập tên và mã số đúng!")

    # Màn hình chơi (10 trạm)
    else:
        q_list = st.session_state.quiz
        step = st.session_state.step
        
        if step < len(q_list) and step < 10:
            st.subheader(f"Trạm số {step + 1}")
            st.markdown(f"<h1 style='text-align: center;'>{st.session_state.char}</h1>", unsafe_allow_html=True)
            
            q = q_list[step]
            st.write(f"### {q['q']}")
            
            for i, ans in enumerate(q['a']):
                if st.button(ans, key=f"btn_{step}_{i}"):
                    if i == q['ok']:
                        st.session_state.score += 1
                        st.success("BẠN GIỎI QUÁ! 👏")
                    else:
                        st.error("CỐ GẮNG EM NHÉ! 😔")
                    
                    st.session_state.step += 1
                    st.rerun()
        
        # Màn hình kết thúc - GIẤY KHEN
        else:
            st.balloons()
            st.markdown("""---""")
            now = datetime.now()
            # Trình bày giấy khen chuẩn Tiếng Việt
            st.markdown(f"""
            <div style="border: 10px double #d4af37; padding: 30px; text-align: center; background-color: white;">
                <p><b>CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM</b></p>
                <p style="text-decoration: underline;"><b>Độc lập - Tự do - Hạnh phúc</b></p>
                <h1 style="color: red; font-size: 60px; margin: 20px 0;">GIẤY KHEN</h1>
                <p style="font-size: 20px;">Thầy (cô) chủ nhiệm tặng em: <b>{st.session_state.st_name.upper()}</b></p>
                <p style="font-size: 20px;">Đã đạt thành tích: <b>{st.session_state.score}/{len(q_list)} điểm</b></p>
                <p style="font-size: 20px;">trong quá trình học tập.</p>
                <p style="text-align: right; margin-top: 50px;">
                    <i>Vĩnh Điều, ngày {now.day} tháng {now.month} năm {now.year}</i>
                </p>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button("QUAY LẠI MÀN HÌNH CHÍNH"):
                st.session_state.playing = False
                st.session_state.step = 0
                st.session_state.score = 0
                st.rerun()