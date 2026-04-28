import streamlit as st
import pandas as pd
from db import get_connection, create_tables

create_tables()

st.set_page_config(page_title="RentEase", layout="wide")

# -----------------------
# Helper Functions
# -----------------------
def get_products():
    conn = get_connection()
    df = pd.read_sql("SELECT * FROM products", conn)
    conn.close()
    return df

def add_product(name, price, stock):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO products (name, price, stock) VALUES (?, ?, ?)",
        (name, price, stock)
    )
    conn.commit()
    conn.close()

def place_order(product):
    conn = get_connection()
    cursor = conn.cursor()

    # reduce stock
    cursor.execute(
        "UPDATE products SET stock = stock - 1 WHERE id = ?",
        (product["id"],)
    )

    # create order
    cursor.execute(
        "INSERT INTO orders (product_id, product_name, price, status) VALUES (?, ?, ?, ?)",
        (product["id"], product["name"], product["price"], "Rented")
    )

    conn.commit()
    conn.close()

def get_orders():
    conn = get_connection()
    df = pd.read_sql("SELECT * FROM orders", conn)
    conn.close()
    return df


# -----------------------
# UI Navigation
# -----------------------
menu = st.sidebar.selectbox(
    "Menu",
    ["Home", "Cart", "My Orders", "Admin"]
)

# -----------------------
# Session Cart
# -----------------------
if "cart" not in st.session_state:
    st.session_state.cart = []


# -----------------------
# HOME PAGE
# -----------------------
if menu == "Home":
    st.title("🏠 Society Rental Store")

    products = get_products()

    cols = st.columns(3)

    for i, row in products.iterrows():
        with cols[i % 3]:
            st.subheader(row["name"])
            st.write(f"₹{row['price']} / 30 mins")

            if row["stock"] > 0:
                st.success("Available")
                if st.button(f"Add to Cart {row['id']}"):
                    st.session_state.cart.append(row.to_dict())
            else:
                st.error("Not Available")


# -----------------------
# CART PAGE
# -----------------------
elif menu == "Cart":
    st.title("🛒 Cart")

    total = 0

    if len(st.session_state.cart) == 0:
        st.info("Cart is empty")

    for item in st.session_state.cart:
        st.write(f"{item['name']} - ₹{item['price']}")
        total += item["price"]

    st.subheader(f"Total: ₹{total}")

    if st.button("Pay via UPI"):
        st.success("UPI Payment Successful (Mock)")

        for item in st.session_state.cart:
            place_order(item)

        st.session_state.cart = []
        st.rerun()


# -----------------------
# ORDERS PAGE
# -----------------------
elif menu == "My Orders":
    st.title("📦 My Orders")

    orders = get_orders()

    for _, row in orders.iterrows():
        st.write(f"{row['product_name']} - ₹{row['price']} - {row['status']}")


# -----------------------
# ADMIN PAGE
# -----------------------
elif menu == "Admin":
    st.title("⚙️ Inventory Management")

    st.subheader("Add Product")

    name = st.text_input("Product Name")
    price = st.number_input("Price", min_value=10)
    stock = st.number_input("Stock", min_value=0)

    if st.button("Add Product"):
        add_product(name, price, stock)
        st.success("Product Added")

    st.subheader("Current Inventory")

    products = get_products()
    st.dataframe(products)
