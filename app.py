import streamlit as st
import pandas as pd
import os
import streamlit.components.v1 as components

# --- FILE PATH FOR DATA ---
DATA_FILE = "student_records.csv"

def load_data():
    if os.path.exists(DATA_FILE):
        return pd.read_csv(DATA_FILE)
    else:
        return pd.DataFrame(columns=["name", "father", "book", "page"])

def save_data(df):
    df.to_csv(DATA_FILE, index=False)

# --- UI CONFIG ---
st.set_page_config(page_title="Student Data System", layout="centered")

# Custom CSS for UI
st.markdown("""
    <style>
    .stButton>button { 
        width: 100%; 
        border-radius: 10px; 
        height: 3em; 
        background-color: #4CAF50; 
        color: white; 
        font-weight: bold; 
    }
    .stTextInput>div>div>input { font-size: 18px; }
    </style>
    """, unsafe_allow_html=True)

# Cursor focus script
focus_script = """
    <script>
        var input = window.parent.document.querySelectorAll('input[type="text"]')[0];
        input.focus();
    </script>
"""

data = load_data()

# --- LOGO DISPLAY FUNCTION (Form ထိပ်မှာပြရန်) ---
def display_logo():
    col1, col2, col3 = st.columns([1, 1.5, 1])
    with col2:
        try:
            st.image("logo.png", use_container_width=True)
        except:
            st.write("### 📚 Student Data System")

# --- SIDEBAR MENU ---
with st.sidebar:
    st.title("Settings & Menu")
    st.markdown("---")
    access_mode = st.radio("Access Mode:", ["View (Mobile)", "Admin (PC)"])
    
    if access_mode == "Admin (PC)":
        password = st.text_input("Admin Password", type="password")
        if password != "1234":
            st.warning("Enter correct password to edit.")
            choice = "Search Only"
        else:
            choice = st.radio("Admin Actions:", ["Data Entry", "Search Only", "View All", "Upload/Delete"])
    else:
        choice = "Search Only"

# --- 1. SEARCH ONLY (Smart Logic) ---
if choice == "Search Only":
    display_logo() # Logo ပြခြင်း
    st.subheader("🔍 Search Student Records")
    search_name = st.text_input("Type Name to Search")
    
    if search_name:
        results = data[data['name'].str.contains(search_name, case=False, na=False)]
        
        if not results.empty:
            if len(results) > 1:
                st.warning(f"Found {len(results)} records. Select Father Name:")
                father_list = results['father'].unique().tolist()
                selected_father = st.selectbox("Select Father Name", ["-- Choose --"] + father_list)
                
                if selected_father != "-- Choose --":
                    final_res = results[results['father'] == selected_father]
                    for idx, row in final_res.iterrows():
                        st.info(f"**Name:** {row['name']} | **Father:** {row['father']}\n\n**Book:** {row['book']} | **Page:** {row['page']}")
            else:
                row = results.iloc[0]
                st.success("Record Found!")
                st.info(f"**Name:** {row['name']} | **Father:** {row['father']}\n\n**Book:** {row['book']} | **Page:** {row['page']}")
        else:
            st.error("No data found.")

# --- 2. ADMIN: DATA ENTRY (With Cursor Focus) ---
elif choice == "Data Entry":
    display_logo() # Logo ပြခြင်း
    st.subheader("📝 Admin: Data Entry Form")
    
    with st.form(key="admin_form", clear_on_submit=True):
        name = st.text_input("Name")
        father = st.text_input("Father")
        book = st.text_input("Book")
        page = st.text_input("Page")
        submit = st.form_submit_button("Save Record")
        
        if submit:
            if name and father:
                new_row = pd.DataFrame([[name, father, book, page]], columns=["name", "father", "book", "page"])
                data = pd.concat([data, new_row], ignore_index=True)
                save_data(data)
                st.success(f"Saved: {name}")
                components.html(focus_script, height=0)
            else:
                st.error("Name and Father are required!")
    
    components.html(focus_script, height=0)

# --- 3. ADMIN: VIEW ALL ---
elif choice == "View All":
    display_logo() # Logo ပြခြင်း
    st.subheader("📊 All Records")
    st.dataframe(data, use_container_width=True)

# --- 4. ADMIN: UPLOAD / DELETE ---
elif choice == "Upload/Delete":
    display_logo() # Logo ပြခြင်း
    st.subheader("⚙️ Data Management")
    
    uploaded_file = st.file_uploader("Upload Excel", type=['xlsx'])
    if uploaded_file:
        df_new = pd.read_excel(uploaded_file)
        df_new.columns = [c.lower() for c in df_new.columns]
        if st.button("Merge Data"):
            data = pd.concat([data, df_new], ignore_index=True)
            save_data(data)
            st.success("Data merged!")
            
    st.markdown("---")
    if st.button("⚠️ Clear All Data"):
        if st.checkbox("Confirm Delete?"):
            if os.path.exists(DATA_FILE):
                os.remove(DATA_FILE)
            data = pd.DataFrame(columns=["name", "father", "book", "page"])
            save_data(data)
            st.success("Cleared!")
            st.rerun()