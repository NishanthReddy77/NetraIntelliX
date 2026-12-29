import streamlit as st
import os
import tempfile
import sys

sys.path.insert(0, os.path.dirname(__file__))
from src.pipeline.screening_pipeline import get_pipeline


st.set_page_config(
    page_title="NetraIntelliX (Streamlit)",
    page_icon="👁️",
    layout="wide"
)

st.title("NetraIntelliX")
st.subheader("Explainable AI-Powered Diabetic Retinopathy Screening")
st.caption("Fallback Streamlit Interface")

pipeline = get_pipeline(model_path="models/netraintellix_resnet18.pth", results_dir="results")

uploaded_file = st.file_uploader(
    "Upload a retinal fundus image",
    type=["png", "jpg", "jpeg"]
)

if uploaded_file is not None:
    st.image(
        uploaded_file,
        caption="Uploaded Fundus Image",
        use_container_width=True
    )

    if st.button("Run Screening"):
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=os.path.splitext(uploaded_file.name)[1]
        ) as temp_file:
            temp_file.write(uploaded_file.getbuffer())
            image_path = temp_file.name

        with st.spinner("Processing retinal fundus image..."):
            res = pipeline.screen(image_path)

        os.unlink(image_path)

        st.subheader("Screening Result")

        if res.status == "COMPLETED" and res.quality["status"] in ["GRADEABLE", "BORDERLINE"]:
            st.success(f"Image Quality: {res.quality['status']}")
            
            q_col1, q_col2 = st.columns([1, 3])
            q_col1.metric("Quality Score", f"{res.quality['score']}/100")
            q_col2.write(res.quality["message"])

            col1, col2, col3, col4 = st.columns([1, 2, 1, 1])
            col1.metric("DR Level", res.prediction["level"])
            col2.write("### Severity")
            col2.write(res.prediction["severity"])
            col3.metric("Confidence", res.prediction["confidence_pct"])
            col4.metric("Referable DR", res.prediction["referable_label"])

            st.subheader("AI Explainability — Grad-CAM")
            if res.explainability and os.path.exists(res.explainability["combined_path"]):
                st.image(
                    res.explainability["combined_path"],
                    caption="Original Fundus Image + Grad-CAM Heatmap",
                    use_container_width=True
                )
        else:
            st.error("Image Rejected")
            st.warning(res.error_message or res.quality.get("message", "Image quality is unsuitable."))