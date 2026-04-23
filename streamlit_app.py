import streamlit as st
import pandas as pd
from datetime import datetime
import os

# 設定要產出的母體資料庫檔名
CSV_FILE = "attendance_log.csv"

# 防呆機制：如果檔案還不存在，系統自動建立一個有標準欄位的空表格
if not os.path.exists(CSV_FILE):
    df_empty = pd.DataFrame(columns=["時間", "場次", "姓名", "動作", "地點"])
    df_empty.to_csv(CSV_FILE, index=False, encoding='utf-8-sig')

# 網頁顯示的標題
st.title("松仁館：內部教育訓練簽到")
st.write("場次：固定式器材-Part.2")

# 限定的教練名單
coaches = ["Jimmy", "Bo", "Liam"]

# 建立輸入表單
with st.form("my_form"):
    coach_name = st.selectbox("1. 選擇您的姓名", ["請選擇"] + coaches)
    action = st.radio("2. 選擇動作", ["簽到 (Check-in)", "簽退 (Check-out)"])
    submitted = st.form_submit_button("確認送出")

    # 按下送出後的系統邏輯
    if submitted:
        if coach_name == "請選擇":
            st.error("防呆警告：請務必選擇您的姓名！")
        else:
            # 讀取現有資料
            df_current = pd.read_csv(CSV_FILE)
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S") # 抓取物理時間
            
            # 防重複與代簽邏輯檢查
            person_records = df_current[df_current["姓名"] == coach_name]
            
            if action == "簽到 (Check-in)" and "簽到 (Check-in)" in person_records["動作"].values and "簽退 (Check-out)" not in person_records["動作"].values:
                st.warning(f"警告：{coach_name} 已經簽到過了，請勿重複操作！")
            elif action == "簽退 (Check-out)" and "簽到 (Check-in)" not in person_records["動作"].values:
                st.warning(f"警告：{coach_name} 您必須先簽到，才能簽退！")
            else:
                # 寫入新資料
                new_data = pd.DataFrame([{
                    "時間": now,
                    "場次": "固定式器材-Part2",
                    "姓名": coach_name,
                    "動作": action,
                    "地點": "松仁館"
                }])
                df_current = pd.concat([df_current, new_data], ignore_index=True)
                df_current.to_csv(CSV_FILE, index=False, encoding='utf-8-sig')
                st.success(f"紀錄成功！{coach_name} 已於 {now} 完成 {action}")

# 教練官專用：產出單次掛載協議所需的 CSV
st.markdown("---")
st.write("🔒 教練官專區：母體資料庫輸出")
df_show = pd.read_csv(CSV_FILE)
st.dataframe(df_show) # 在網頁上預覽表格

# 建立下載按鈕
with open(CSV_FILE, "rb") as file:
    st.download_button(
        label="下載 CSV 檔案 (可直接匯入 Apple Numbers)",
        data=file,
        file_name="Master_Attendance.csv",
        mime="text/csv"
    )
