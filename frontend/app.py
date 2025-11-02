import streamlit as st
import requests
from datetime import datetime, timedelta, timezone
import pandas as pd
import time

API_BASE_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="🚀 API TODO APP",
    layout="wide",
    initial_sidebar_state="expanded" 
)

st.markdown("""
<style>
.css-h5fmh6 {
    background-color: #0c0d16; /* Dark background */
    color: #e6e6fa; /* Light text */
}
/* Main App Styling for Dark Vibe */
section.main {
    background-color: #121212; 
    color: #00ff00; /* Neon Green text for alerts */
}
/* Alarms/Ringing effect */
@keyframes ring {
  0% { transform: scale(1); opacity: 1; }
  50% { transform: scale(1.1); opacity: 0.7; }
  100% { transform: scale(1); opacity: 1; }
}
.ringing {
    color: #ff0000; /* Red alarm text */
    font-size: 24px;
    font-weight: bold;
    animation: ring 0.5s infinite alternate;
}
</style>
""", unsafe_allow_html=True)



def create_item(name, description, scheduled_time):
    utc_time = scheduled_time.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
    data = {
        "name": name,
        "description": description,
        "scheduled_time": utc_time
    }
    response = requests.post(f"{API_BASE_URL}/items/", json=data)
    return response.json()

def get_all_items(status=None, name=None):
    params = {}
    if status:
        params["status"] = status
    if name:
        params["name"] = name
    response = requests.get(f"{API_BASE_URL}/items/", params=params)
    return response.json()

def delete_item(item_id):
    response = requests.delete(f"{API_BASE_URL}/items/{item_id}")
    return response.status_code == 200


def update_item(item_id, name, description, scheduled_time=None, status=None):
    data = {}
    if name is not None:
        data["name"] = name
    if description is not None:
        data["description"] = description
        
    if scheduled_time:
        if isinstance(scheduled_time, datetime):
            utc_time = scheduled_time.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
            data["scheduled_time"] = utc_time
            
    if status is not None:
        data["status"] = status
        
    if not data:
        return {"detail": "No fields provided for update."}

    response = requests.put(f"{API_BASE_URL}/items/{item_id}", json=data)
    
    if response.status_code == 200:
        return response.json()
    else:
        try:
            return response.json()
        except requests.exceptions.JSONDecodeError:
            return {"detail": f"Server Error (Status {response.status_code}): {response.text[:100]}"}


with st.sidebar:
    # 🚨 Updated Title
    st.title("🚀 API TODO APP")
    st.markdown("---")
    
    # Navigation Radio Button
    page = st.radio("Go to:", [" Schedule New Task", "View & Manage Tasks"])
    st.markdown("---")
    
    # Credit to Hamza Shabbir
    st.caption("Created by Hamza Shabbir (using FastAPI & Streamlit)")
    
    # 🔗 GitHub Link Section
    st.markdown("---")
    
    # 🚨 Yahan apna GitHub Link daalo!
    github_link = "https://github.com/hamza-shabbir-ansari" 
    
    # HTML aur Markdown ka use karke clickable icon aur text
    st.markdown(
        f"""
        **Project  Source  Code**
        
        <a href="{github_link}" target="_blank" style="text-decoration: none;">
            <img src="https://img.icons8.com/color/48/github--v1.png" width="24" style="vertical-align: middle; margin-right: 5px;">
            <span style="font-size: 14px; color: #add8e6;">Hamza's GitHub Link</span>
        </a>
        """, 
        unsafe_allow_html=True
    )
    # --- GitHub Code End ---


# 2. Main Page Logic
# Yahan sirf page ka naam title mein aayega
st.title(f"{page}")
st.markdown("---")

if page == " Schedule New Task":
    st.header("Schedule a New Item/Alarm 🔔")
    
    with st.form("new_item_form"):
        name = st.text_input("Task Name/Title", max_chars=100)
        description = st.text_area("Details (Optional)")
        
        now_local = datetime.now()
        
        col1, col2 = st.columns(2)
        with col1:
            date_val = st.date_input("Alarm Date", value=now_local.date())
        with col2:
            time_val = st.time_input("Alarm Time", value=now_local.time())
        
        scheduled_time = datetime.combine(date_val, time_val)
        
        submitted = st.form_submit_button("Schedule Task")

        if submitted:
            if not name:
                st.error("Task Name is required.")
            elif scheduled_time < datetime.now() + timedelta(seconds=2):
                 st.error("Scheduled time must be in the future.")
            else:
                result = create_item(name, description, scheduled_time)
                
                if "detail" in result:
                    st.error(f"Error: {result['detail']}")
                else:
                    st.success(f"Task Scheduled! ⏳")
                    st.markdown(f"**Your Item ID is:** **`{result['id']}`**")
                    st.markdown(f"**Scheduled for:** **`{result['scheduled_time'][:-7].replace('T', ' ')} UTC`**")
                    st.info("The item will be listed (Alarm will trigger) at the scheduled time.")

elif page == "View & Manage Tasks":
    st.header("All Items & Alarm Status")
    
    col_search, col_filter = st.columns([3, 1])
    with col_search:
        search_name = st.text_input("🔍 Search by Name", placeholder="Enter task name to search...")
    with col_filter:
        status_filter = st.selectbox("Filter by Status", ["ALL", "PENDING", "LISTED", "DELETED"])
        
    st.subheader("Task Management (Update Item)")
    
    with st.form("update_item_form", clear_on_submit=False):
        st.caption("Enter ID and the field(s) you want to change. Leave other fields empty to keep the current value.")
        
        col_up_1, col_up_2, col_up_3 = st.columns(3)
        
        with col_up_1:
            update_id = st.number_input("Enter ID to Update", min_value=1, step=1, key="update_id_input")
            new_name = st.text_input("New Task Name", key="update_name")
            
        with col_up_2:
            new_description = st.text_area("New Details", key="update_desc")
            new_status = st.selectbox("New Status", ["", "PENDING", "DELETED"], key="update_status")
        
        with col_up_3:
            st.markdown("##### New Scheduled Time")
            new_date = st.date_input("New Date", value=None, key="update_date")
            new_time = st.time_input("New Time", value=None, key="update_time")
        
        update_submitted = st.form_submit_button("Update Task")
        
        if update_submitted:
            if update_id:
                new_scheduled_time = None
                if new_date and new_time:
                    new_scheduled_time = datetime.combine(new_date, new_time)
                    
                    if new_scheduled_time < datetime.now() + timedelta(seconds=2):
                        st.error("New scheduled time must be in the future.")
                        st.stop()
                
                update_result = update_item(
                    item_id=update_id,
                    name=new_name if new_name else None,
                    description=new_description if new_description else None,
                    scheduled_time=new_scheduled_time,
                    status=new_status if new_status else None
                )
                
                if "id" in update_result:
                    st.success(f"Task ID **{update_id}** updated successfully! List is refreshing.")
                    st.rerun()
                elif "detail" in update_result:
                    st.error(f"Update Error: {update_result['detail']}")
                else:
                    st.warning("No changes were made or item not found. Check the ID.")
            else:
                st.error("Please enter the Task ID to update.")


    st.subheader("Task Management (Delete by ID)")
    col_id, col_btn = st.columns([1, 1])
    with col_id:
        id_to_delete = st.number_input("Enter ID to Delete", min_value=1, step=1, key="delete_id")
    with col_btn:
        st.markdown("##")
        if st.button("Delete Task", key="delete_btn"):
            if id_to_delete:
                if delete_item(id_to_delete):
                    st.success(f"Task ID **{id_to_delete}** deleted.")
                    st.rerun() 
                else:
                    st.error(f"Could not delete ID **{id_to_delete}**. Maybe it doesn't exist.")
            else:
                st.warning("Please enter a valid ID.")

    
    placeholder = st.empty() 
    
    while True:
        try:
            status_param = status_filter if status_filter != "ALL" else None
            
            all_items = get_all_items(status=status_param, name=search_name)
            
            df = pd.DataFrame(all_items)
            
            if not df.empty:
                df['scheduled_time'] = pd.to_datetime(df['scheduled_time'], format='ISO8601').dt.strftime('%Y-%m-%d %H:%M:%S UTC')
                df['created_at'] = pd.to_datetime(df['created_at'], format='ISO8601').dt.strftime('%Y-%m-%d %H:%M:%S UTC')
                df = df.rename(columns={'id': 'ID', 'name': 'Task Name', 'description': 'Description', 'status': 'Status'})
                
                ringing_items = df[df['Status'] == 'LISTED']
                if not ringing_items.empty:
                    placeholder.markdown("<div class='ringing'>🚨 ALARM: Active Tasks Found! 🚨</div>", unsafe_allow_html=True)
                    placeholder.dataframe(df[['ID', 'Task Name', 'Status', 'scheduled_time', 'created_at']], use_container_width=True)
                else:
                    placeholder.empty()
                    st.dataframe(df[['ID', 'Task Name', 'Status', 'scheduled_time', 'created_at']], use_container_width=True)
                
            else:
                placeholder.info("No tasks found matching the criteria.")

        except requests.exceptions.ConnectionError:
            st.error("Backend API is not running. Please run `uvicorn backend.app:app --reload` in the backend directory.")
        
        time.sleep(3) 
        st.rerun()