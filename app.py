import streamlit as st
from state import BookingState
from graph import build_graph
from datetime import datetime

def main():
    st.set_page_config(page_title="Agentic AI Booking System", layout="wide")
    st.title("🤖 Agentic AI Booking Assistant")
    st.write("Describe your trip (e.g., 'Flight from NYC to LA on 2025-10-15 and hotel in LA'). I'll handle the rest!")

    # Sidebar for config
    with st.sidebar:
        st.header("Settings")
        if st.button("New Conversation"):
            for key in st.session_state.keys():
                del st.session_state[key]

    # Initialize
    if "state" not in st.session_state:
        st.session_state.state = BookingState(
            user_query="", parsed_intent={}, search_results={}, confirmed_bookings={},
            booking_details={}, error_messages=[], current_task=None, missing_fields={},
            validation_results={}, human_input={}
        )
    if "graph" not in st.session_state:
        st.session_state.graph = build_graph()
    if "config" not in st.session_state:
        st.session_state.config = {"configurable": {"thread_id": "session_1"}}
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # User input
    if prompt := st.chat_input("Your booking request:"):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            state = st.session_state.state
            state["user_query"] = prompt
            result = st.session_state.graph.invoke(state, st.session_state.config)
            st.session_state.state = result
            msg = f"Understood! Processing {result.get('current_task', 'your request')}..."
            st.markdown(msg)
            st.session_state.messages.append({"role": "assistant", "content": msg})

    # Dynamic HITL based on current_task
    state = st.session_state.state
    if state.get("current_task") == "error":
        st.error("Error: " + "; ".join(state["error_messages"]))
    elif state.get("missing_fields"):
        with st.chat_message("assistant"):
            st.info("Missing details—please fill below:")
            with st.form("missing_form", clear_on_submit=True):
                cols = st.columns(2)
                for i, (typ, fields) in enumerate(state["missing_fields"].items()):
                    with cols[i % 2]:
                        for field in fields:
                            value = st.text_input(f"{typ} {field}", key=f"miss_{typ}_{field}")
                if st.form_submit_button("Update & Continue"):
                    # Update parsed_intent
                    updated = state["parsed_intent"].copy()
                    for typ in updated:
                        item = updated[typ][0]
                        for field in state["missing_fields"].get(typ, []):
                            val = st.session_state.get(f"miss_{typ}_{field}")
                            if val and field.endswith("_date"):
                                try:
                                    val = datetime.strptime(val, "%Y-%m-%d").date()
                                except ValueError:
                                    st.error(f"Invalid date for {field}")
                                    continue
                            item[field] = val or item.get(field)
                    state["parsed_intent"] = updated
                    st.session_state.graph.update_state(st.session_state.config, state)
                    st.rerun()
    elif state.get("current_task") == "select_options" and state.get("search_results"):
        with st.chat_message("assistant"):
            st.write("Here are your options:")
            selected = {}
            for typ, results in state["search_results"].items():
                if results:
                    st.subheader(f"{typ.capitalize()} Options")
                    options = {r["id"]: r for r in results}
                    col1, col2, col3 = st.columns(3)
                    for rid, opt in options.items():
                        with col1 if rid == list(options)[0] else col2 if rid == list(options)[1] else col3:
                            with st.expander(f"{opt.get('airline', opt.get('name', opt.get('operator', '')))} - ${opt['price']}"):
                                st.write(opt)
                            if st.button(f"Select {rid}", key=f"sel_{typ}_{rid}"):
                                selected[typ] = opt
                    state["human_input"]["selected_options"] = selected
            with st.form("sel_form"):
                if st.form_submit_button("Next: Confirm"):
                    st.session_state.graph.update_state(st.session_state.config, state, as_node="user_selection")
                    st.rerun()
    elif state.get("current_task") == "book" and state.get("search_results"):
        with st.chat_message("assistant"):
            st.write("Confirm your bookings:")
            confirmations = {}
            for typ, results in state["search_results"].items():
                if results and state["human_input"].get("selected_options", {}).get(typ):
                    opt = state["human_input"]["selected_options"][typ]
                    confirmations[typ] = st.checkbox(f"Book {typ}: {opt.get('airline', opt.get('name', ''))} - ${opt['price']}", key=f"conf_{typ}")
            modify = st.checkbox("Modify options")
            with st.form("conf_form"):
                if st.form_submit_button("Confirm & Book"):
                    state["human_input"]["confirmations"] = confirmations
                    if modify:
                        state["current_task"] = "select_options"  # Loop back
                    st.session_state.graph.update_state(st.session_state.config, state, as_node="granular_confirmation")
                    st.rerun()

    # Final output
    if state.get("booking_details"):
        with st.chat_message("assistant"):
            st.success("Bookings confirmed! Your itinerary:")
            for typ, details in state["booking_details"].items():
                st.write(f"**{typ.capitalize()}:** {details}")
            if st.button("Email Itinerary", key="email"):
                st.info("Mock email sent!")  # Integrate SendGrid later
    if state.get("error_messages"):
        st.error("Issues: " + "; ".join(state["error_messages"]))

if __name__ == "__main__":
    main()
