import streamlit as st
import requests

# Set up the page layout
st.set_page_config(page_title="AI Document Extractor", page_icon="📄", layout="centered")

st.title("AI Legal Metadata Extractor")
st.write("Upload a rental agreement (.docx, .png, or .pdf) to instantly extract its key metadata using Vision AI.")


uploaded_file = st.file_uploader("Choose a document", type=["docx", "png", "pdf"])

if uploaded_file is not None:
    if st.button("Extract Metadata", type="primary"):
        with st.spinner("Analyzing document..."):
            
            
            files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
            
            try:
            
                response = requests.post("http://127.0.0.1:8000/extract/", files=files)
                
                if response.status_code == 200:
                    data = response.json()
                    metadata = data.get("extracted_metadata", {})
                    
                    st.success("Extraction Complete!")
                    
                    
                    st.subheader("Extracted Details")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.metric(label="Agreement Value", value=metadata.get("Agreement Value", "N/A"))
                        st.metric(label="Start Date", value=metadata.get("Agreement Start Date", "N/A"))
                        st.metric(label="Party One", value=metadata.get("Party One", "N/A"))
                        
                    with col2:
                        st.metric(label="Renewal Notice (Days)", value=metadata.get("Renewal Notice (Days)", "N/A"))
                        st.metric(label="End Date", value=metadata.get("Agreement End Date", "N/A"))
                        st.metric(label="Party Two", value=metadata.get("Party Two", "N/A"))
                    
                
                    with st.expander("View Raw JSON Output"):
                        st.json(data)
                        
                else:
                    st.error(f"API Error {response.status_code}: {response.text}")
                    
            except Exception as e:
                st.error("Failed to connect to the backend. Is your FastAPI server running on port 8000?")