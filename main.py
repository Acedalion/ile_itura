import streamlit as st
import os
from PIL import Image

st.title("Ile Itura, a Real Estate Connect: Connecting Landlords and Tenants in Nigeria while ensuring comfort and security for all parties involved.")

# Sidebar for role selection (added Admin role)
role = st.sidebar.selectbox("Select Your Role", ["Landlord", "Tenant", "Admin"])

# Set background based on role with iOS-like transition
if role == "Tenant":
    bg_color = "#03045E"  # custom blue
else:
    bg_color = "#D3D3D3"  # ash

st.markdown(f"""
<style>
body {{
    background-color: {bg_color};
    transition: background-color 0.8s ease-in-out;
}}
</style>
""", unsafe_allow_html=True)

# Initialize session state for properties
if 'properties' not in st.session_state:
    st.session_state.properties = []

# Function to save uploaded files
def save_uploaded_file(uploaded_file, folder="uploads"):
    if not os.path.exists(folder):
        os.makedirs(folder)
    with open(os.path.join(folder, uploaded_file.name), "wb") as f:
        f.write(uploaded_file.getbuffer())
    return os.path.join(folder, uploaded_file.name)

if role == "Landlord":
    st.header("🏠 Landlord Dashboard: Upload Your Property")

    with st.form("property_form"):
        property_name = st.text_input("Property Name")
        description = st.text_area("Property Description")
        location = st.text_input("Location")
        price = st.number_input("Monthly Rent (₦)", min_value=0, step=1000)
        bedrooms = st.number_input("Number of Bedrooms", min_value=0, step=1)
        bathrooms = st.number_input("Number of Bathrooms", min_value=0, step=1)

        images = st.file_uploader("Upload Property Images", type=["jpg", "png", "jpeg"], accept_multiple_files=True)
        videos = st.file_uploader("Upload Property Videos", type=["mp4", "avi", "mov"], accept_multiple_files=True)

        submitted = st.form_submit_button("Submit Property")

        if submitted:
            if not property_name or not description or not location or price <= 0:
                st.error("Please fill in all required fields.")
            else:
                # Save images and videos
                image_paths = []
                video_paths = []

                if images:
                    for img in images:
                        path = save_uploaded_file(img)
                        image_paths.append(path)

                if videos:
                    for vid in videos:
                        path = save_uploaded_file(vid)
                        video_paths.append(path)

                # Add property to session state
                property_data = {
                    "name": property_name,
                    "description": description,
                    "location": location,
                    "price": price,
                    "bedrooms": bedrooms,
                    "bathrooms": bathrooms,
                    "images": image_paths,
                    "videos": video_paths,
                    "landlord": "Current Landlord"  # In a real app, use user authentication
                }
                st.session_state.properties.append(property_data)
                st.success("Property uploaded successfully!")

    # Display landlord's properties
    st.subheader("Your Properties")
    if st.session_state.properties:
        for prop in st.session_state.properties:
            with st.expander(f"{prop['name']} - ₦{prop['price']:,}"):
                st.write(f"**Location:** {prop['location']}")
                st.write(f"**Description:** {prop['description']}")
                st.write(f"**Bedrooms:** {prop['bedrooms']}, **Bathrooms:** {prop['bathrooms']}")

                if prop['images']:
                    st.write("**Images:**")
                    cols = st.columns(min(len(prop['images']), 3))
                    for i, img_path in enumerate(prop['images']):
                        try:
                            img = Image.open(img_path)
                            cols[i % 3].image(img, caption=f"Image {i+1}", use_column_width=True)
                        except:
                            st.write(f"Could not load image: {img_path}")

                if prop['videos']:
                    st.write("**Videos:**")
                    for vid_path in prop['videos']:
                        st.video(vid_path)
    else:
        st.info("No properties uploaded yet.")

elif role == "Tenant":
    st.header("🏡 Tenant Dashboard: Find Your Perfect Home")

    # Search and filter
    search_location = st.text_input("Search by Location")
    max_price = st.number_input("Maximum Monthly Rent (₦)", min_value=0, step=1000, value=100000)

    # Display properties
    st.subheader("Available Properties")
    filtered_properties = [
        prop for prop in st.session_state.properties
        if (not search_location or search_location.lower() in prop['location'].lower()) and prop['price'] <= max_price
    ]

    if filtered_properties:
        for prop in filtered_properties:
            with st.expander(f"{prop['name']} - ₦{prop['price']:,} per month"):
                st.write(f"**Location:** {prop['location']}")
                st.write(f"**Description:** {prop['description']}")
                st.write(f"**Bedrooms:** {prop['bedrooms']}, **Bathrooms:** {prop['bathrooms']}")

                if prop['images']:
                    st.write("**Images:**")
                    cols = st.columns(min(len(prop['images']), 3))
                    for i, img_path in enumerate(prop['images']):
                        try:
                            img = Image.open(img_path)
                            cols[i % 3].image(img, caption=f"Image {i+1}", use_column_width=True)
                        except:
                            st.write(f"Could not load image: {img_path}")

                if prop['videos']:
                    st.write("**Videos:**")
                    for vid_path in prop['videos']:
                        st.video(vid_path)

                # Contact
                if st.button(f"Contact Landlord for {prop['name']}", key=f"contact_{prop['name']}"):
                    st.info("Contact form would open here. In a real app, this would send an email or message to the landlord.")
    else:
        st.info("No properties match your search criteria.")

elif role == "Admin":
    # Simple admin authentication and admin-only UI
    st.header("🔒 Admin Panel")

    # Initialize admin auth state
    if 'admin_authenticated' not in st.session_state:
        st.session_state.admin_authenticated = False

    # Default admin credentials (override with env vars)
    admin_email = os.environ.get("ADMIN_EMAIL", "adetola.coke@gmail")
    admin_password = os.environ.get("ADMIN_PASSWORD", "vscode123")

    if not st.session_state.admin_authenticated:
        st.sidebar.markdown("**Admin Login**")
        entered_email = st.sidebar.text_input("Admin Email")
        entered_password = st.sidebar.text_input("Password", type="password")
        if st.sidebar.button("Login as Admin"):
            if entered_email == admin_email and entered_password == admin_password:
                st.session_state.admin_authenticated = True
                st.success("Admin authenticated")
            else:
                st.error("Invalid admin credentials")

    if st.session_state.admin_authenticated:
        st.subheader("All Properties (admin)")

        # Show all properties with delete capability
        to_delete = None
        if st.session_state.properties:
            for i, prop in enumerate(st.session_state.properties):
                with st.expander(f"{prop['name']} - ₦{prop['price']:,} (id={i})"):
                    st.write(f"**Location:** {prop['location']}")
                    st.write(f"**Description:** {prop['description']}")
                    st.write(f"**Bedrooms:** {prop['bedrooms']}, **Bathrooms:** {prop['bathrooms']}")

                    if prop['images']:
                        st.write("**Images:**")
                        cols = st.columns(min(len(prop['images']), 3))
                        for j, img_path in enumerate(prop['images']):
                            try:
                                img = Image.open(img_path)
                                cols[j % 3].image(img, caption=f"Image {j+1}", use_column_width=True)
                            except:
                                st.write(f"Could not load image: {img_path}")

                    if prop['videos']:
                        st.write("**Videos:**")
                        for vid_path in prop['videos']:
                            st.video(vid_path)

                    if st.button("Delete Property", key=f"del_{i}"):
                        to_delete = i

            if to_delete is not None:
                st.session_state.properties.pop(to_delete)
                st.success("Property deleted")
                st.experimental_rerun()
        else:
            st.info("No properties available.")

        st.markdown("---")
        if st.button("Logout as Admin"):
            st.session_state.admin_authenticated = False
            st.success("Logged out")

        st.markdown("**Admin notes:** Set `ADMIN_EMAIL` and `ADMIN_PASSWORD` env vars to override defaults.")

# Footer
st.markdown("---")
st.markdown("For more enquiries contact adetola.coke@gmail.com")