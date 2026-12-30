
import os
import streamlit as st
from dotenv import load_dotenv

from pydantic_ai import Agent
from pydantic_ai.models.google import GoogleModel
from pydantic_ai.providers.google import GoogleProvider

from tools import place_order, book_table, submit_complaint

# Load API key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

st.set_page_config(
    page_title="AL TAWAKKAL FOOD HUB AI",
    page_icon="🍔",
    layout="centered"
)

st.title("🍔 AL TAWAKKAL FOOD HUB")
st.markdown("""
<style>
.stApp {
    background-color: #111111;
    color: #ffffff;
}

h1, h2, h3 {
    color: #D4AF37 !important;
}

.stChatMessage {
    background-color: #222222;
    border-radius: 12px;
}

.stChatInput {
    border: 1px solid #D4AF37;
}
</style>
""", unsafe_allow_html=True)
st.subheader("Your AI Restaurant Assistant")
st.markdown("## 🍽️ Our Menu")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### 🍔 Zinger Burger")
    st.write("Price: Rs. 650")

    st.markdown("### 🍕 Chicken Pizza")
    st.write("Price: Rs. 1200")

    st.markdown("### 🍟 French Fries")
    st.write("Price: Rs. 300")

with col2:
    st.markdown("### 🍛 Chicken Biryani")
    st.write("Price: Rs. 450")

    st.markdown("### 🥤 Cold Drink")
    st.write("Price: Rs. 100")
st.markdown("## 🛒 Order Your Food")

with st.form("food_order_form"):
    customer_name = st.text_input("Your Name")

    food_item = st.selectbox(
        "Select Food",
        [
            "Zinger Burger",
            "Chicken Pizza",
            "French Fries",
            "Chicken Biryani",
            "Cold Drink"
        ]
    )

    quantity = st.number_input(
        "Quantity",
        min_value=1,
        max_value=20,
        value=1
    )

    if st.form_submit_button("Place Order"):
        if customer_name.strip():
            order_result = place_order(
                customer_name,
                food_item,
                int(quantity)
            )

            if "error" in order_result:
                st.error(order_result["error"])
            else:
                st.success("Your order has been recorded!")
                st.write(order_result["order"])
        else:
            st.warning("Please enter your name.")
st.divider()
st.markdown("## 🪑 Book a Table")

with st.form("reservation_form"):
    reservation_name = st.text_input("Customer Name")

    reservation_date = st.date_input("Reservation Date")

    reservation_time = st.selectbox(
        "Select Time",
        [
            "12:00 PM",
            "1:00 PM",
            "2:00 PM",
            "3:00 PM",
            "4:00 PM",
            "5:00 PM",
            "6:00 PM",
            "7:00 PM",
            "8:00 PM",
            "9:00 PM",
            "10:00 PM"
        ]
    )

    guests = st.number_input(
        "Number of Guests",
        min_value=1,
        max_value=20,
        value=2
    )

    if st.form_submit_button("Book Table"):
        if reservation_name.strip():
            reservation_result = book_table(
                reservation_name,
                reservation_date.strftime("%Y-%m-%d"),
                reservation_time,
                int(guests)
            )

            if "error" in reservation_result:
                st.error(reservation_result["error"])
            else:
                st.success("Your reservation request has been recorded!")
                st.write(reservation_result["reservation"])
        else:
            st.warning("Please enter your name.")

if not api_key:
    st.error("Gemini API key not found. Please check your .env file.")
    st.stop()

# Connect Gemini with Pydantic AI
provider = GoogleProvider(api_key=api_key)
model = GoogleModel("gemini-3.5-flash-lite", provider=provider)

agent = Agent(
    model,
    system_prompt="""
    You are AL TAWAKKAL FOOD HUB's helpful AI assistant.

    Restaurant details:
    - Name: AL TAWAKKAL FOOD HUB
    - Address: North Nazimabad, Karachi
    - Opening hours: 12 PM to 11 PM

    Our complete menu is:
    - Zinger Burger: Rs. 650
    - Chicken Pizza: Rs. 1200
    - French Fries: Rs. 300
    - Chicken Biryani: Rs. 450
    - Cold Drink: Rs. 100

    When a customer asks for the menu, immediately
    show all available items with their prices.
    Do not ask which category they want.

    Help customers with:
    1. Food menu and prices.
    2. Food orders.
    3. Table reservations.
    4. Customer complaints.

    Use the available tools when customers want to place
    an order, reserve a table, or submit a complaint.

    Ask for missing information before using a tool.
    Never invent menu items or prices.
    Be polite and respond in the customer's language.
    Do not claim a reservation or order is confirmed
    when the tool only records a request.
    """
)

# Register restaurant tools
agent.tool_plain(place_order)
agent.tool_plain(book_table)
agent.tool_plain(submit_complaint)

# Chat history
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "agent_history" not in st.session_state:
    st.session_state.agent_history = []

# Display old messages
for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Customer input
prompt = st.chat_input("Ask about food, orders or reservations...")

st.markdown("## 📝 Customer Complaint")

with st.form("complaint_form"):
    complaint_name = st.text_input("Your Name", key="complaint_name")

    complaint_text = st.text_area(
        "Describe Your Complaint",
        placeholder="Please tell us about your issue..."
    )

    if st.form_submit_button("Submit Complaint"):
        if complaint_name.strip() and complaint_text.strip():
            complaint_result = submit_complaint(
                complaint_name,
                complaint_text
            )

            if "error" in complaint_result:
                st.error(complaint_result["error"])
            else:
                st.success("Your complaint has been recorded!")
                st.write(complaint_result["complaint"])
        else:
            st.warning("Please enter your name and complaint.")

if prompt:
    st.session_state.chat_history.append(
        {"role": "user", "content": prompt}
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("AL TAWAKKAL FOOD HUB AI is thinking..."):
            try:
                result = agent.run_sync(
                    prompt,
                    message_history=st.session_state.agent_history
                )

                answer = str(result.output)
                st.markdown(answer)

                st.session_state.agent_history = result.all_messages()

                st.session_state.chat_history.append(
                    {"role": "assistant", "content": answer}
                )

            except Exception as e:
                st.error(f"Something went wrong: {e}")
