# app.py
import streamlit as st
import sqlite3
import pandas as pd
import os

# =====================
# إعداد قاعدة البيانات
# =====================
DB_PATH = "products.db"
if not os.path.exists(DB_PATH):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            profit_margin REAL DEFAULT 0,
            tax REAL DEFAULT 0
        )
    ''')
    conn.commit()
    conn.close()

# =====================
# دوال قاعدة البيانات
# =====================
def add_product(name, quantity, unit_price, profit_margin=0, tax=0):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        INSERT INTO products (name, quantity, unit_price, profit_margin, tax)
        VALUES (?, ?, ?, ?, ?)
    ''', (name, quantity, unit_price, profit_margin, tax))
    conn.commit()
    conn.close()

def get_all_products():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT * FROM products')
    rows = c.fetchall()
    conn.close()
    return rows

# =====================
# دوال المساعدة
# =====================
def calculate_final_price(quantity, unit_price, profit_margin=0, tax=0):
    base_price = quantity * unit_price
    price_with_profit = base_price * (1 + profit_margin/100)
    final_price = price_with_profit * (1 + tax/100)
    return round(final_price, 2)

def export_to_excel(products, filename="exported_products.xlsx"):
    df = pd.DataFrame(products, columns=["ID","Name","Quantity","Unit Price","Profit Margin","Tax"])
    df["Final Price"] = df.apply(lambda row: calculate_final_price(row["Quantity"], row["Unit Price"], row["Profit Margin"], row["Tax"]), axis=1)
    df.to_excel(filename, index=False)
    return filename

# =====================
# إعداد الواجهة
# =====================
st.set_page_config(page_title="🛒 Product Pricing App", layout="wide")

# اختيار اللغة
language = st.sidebar.selectbox("Language / اللغة", ["English", "عربي"])

# نصوص حسب اللغة
texts = {
    "English": {
        "title": "🛒 Product Pricing App",
        "menu": ["Add Product", "View Products", "Dashboard", "Upload File", "Chat"],
        "add_product": "Add New Product",
        "product_name": "Product Name",
        "quantity": "Quantity",
        "unit_price": "Unit Price",
        "profit": "Profit Margin %",
        "tax": "Tax %",
        "add_button": "Add Product",
        "success_add": "Product added successfully!",
        "view_products": "Product List",
        "export_excel": "Export to Excel",
        "no_products": "No products yet.",
        "dashboard": "📊 Dashboard",
        "total_price": "Total Price of All Products",
        "avg_profit": "Average Profit Margin",
        "upload_file": "Upload Excel or CSV File",
        "chat": "💬 Customer Chat",
        "enter_message": "Type your message here",
        "send": "Send",
        "reply": "Reply from admin will appear here"
    },
    "عربي": {
        "title": "🛒 تطبيق تسعير المنتجات",
        "menu": ["إضافة منتج", "عرض المنتجات", "Dashboard", "رفع ملف", "دردشة"],
        "add_product": "إضافة منتج جديد",
        "product_name": "اسم المنتج",
        "quantity": "الكمية",
        "unit_price": "سعر الوحدة",
        "profit": "هامش الربح %",
        "tax": "الضريبة %",
        "add_button": "أضف المنتج",
        "success_add": "تمت إضافة المنتج بنجاح!",
        "view_products": "قائمة المنتجات",
        "export_excel": "تصدير إلى Excel",
        "no_products": "لا يوجد منتجات حتى الآن.",
        "dashboard": "📊 لوحة التحكم",
        "total_price": "السعر الإجمالي لجميع المنتجات",
        "avg_profit": "متوسط نسبة الربح",
        "upload_file": "رفع ملف Excel أو CSV",
        "chat": "💬 دردشة العملاء",
        "enter_message": "اكتب رسالتك هنا",
        "send": "إرسال",
        "reply": "سيتم الرد لاحقًا من الإدارة"
    }
}

t = texts[language]

# تصميم CSS بسيط
st.markdown(
    """
    <style>
    body {background-color: #f0f8ff; color: #333;}
    h1, h2, h3 {color: #003366;}
    .stButton>button {background-color: #3399ff; color: white; font-weight: bold;}
    .stDataFrame th {background-color: #cce6ff; color: #003366;}
    </style>
    """, unsafe_allow_html=True
)

st.title(t["title"])

menu_choice = st.sidebar.selectbox("Menu / القائمة", t["menu"])

# =====================
# إضافة منتج
# =====================
if menu_choice == t["menu"][0]:
    st.subheader(t["add_product"])
    name = st.text_input(t["product_name"])
    quantity = st.number_input(t["quantity"], min_value=1)
    unit_price = st.number_input(t["unit_price"], min_value=0.0, format="%.2f")
    profit = st.number_input(t["profit"], min_value=0.0, max_value=100.0)
    tax = st.number_input(t["tax"], min_value=0.0, max_value=100.0)
    
    if st.button(t["add_button"]):
        add_product(name, quantity, unit_price, profit, tax)
        st.success(t["success_add"])

# =====================
# عرض المنتجات
# =====================
elif menu_choice == t["menu"][1]:
    st.subheader(t["view_products"])
    products = get_all_products()
    if products:
        df = pd.DataFrame(products, columns=["ID","Name","Quantity","Unit Price","Profit Margin","Tax"])
        df["Final Price"] = df.apply(lambda row: calculate_final_price(row["Quantity"], row["Unit Price"], row["Profit Margin"], row["Tax"]), axis=1)
        st.dataframe(df)
        if st.button(t["export_excel"]):
            file = export_to_excel(products)
            st.success(f"Exported: {file}")
    else:
        st.info(t["no_products"])

# =====================
# Dashboard
# =====================
elif menu_choice == t["menu"][2]:
    st.subheader(t["dashboard"])
    products = get_all_products()
    if products:
        total_price = sum([calculate_final_price(p[2],p[3],p[4],p[5]) for p in products])
        avg_profit = sum([p[4] for p in products])/len(products)
        st.metric(t["total_price"], f"{total_price}")
        st.metric(t["avg_profit"], f"{avg_profit:.2f} %")
    else:
        st.info(t["no_products"])

# =====================
# رفع ملف
# =====================
elif menu_choice == t["menu"][3]:
    st.subheader(t["upload_file"])
    uploaded_file = st.file_uploader("", type=["xlsx","csv"])
    if uploaded_file:
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
        st.dataframe(df)
        for idx, row in df.iterrows():
            add_product(row["Name"], row["Quantity"], row["Unit Price"], row.get("Profit Margin",0), row.get("Tax",0))
        st.success(t["success_add"])

# =====================
# دردشة العملاء
# =====================
elif menu_choice == t["menu"][4]:
    st.subheader(t["chat"])
    if "messages" not in st.session_state:
        st.session_state.messages = []

    user_input = st.text_input(t["enter_message"])
    if st.button(t["send"]):
        if user_input:
            st.session_state.messages.append({"user": user_input, "reply": t["reply"]})
            st.experimental_rerun()

    for msg in st.session_state.messages:
        st.markdown(f"**{t['menu'][4]} - العميل:** {msg['user']}")
        st.markdown(f"**{t['menu'][4]} - الرد:** {msg['reply']}")
