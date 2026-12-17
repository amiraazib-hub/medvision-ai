import numpy as np
import pydicom
from pydicom.dataset import FileDataset
import streamlit as st
import matplotlib.pyplot as plt

def generate_sample_dicom():
    file_meta = pydicom.dataset.FileMetaDataset()
    file_meta.MediaStorageSOPClassUID = '1.2.840.10008.5.1.4.1.1.2'
    file_meta.MediaStorageSOPInstanceUID = '1.2.3.4.5.6.7'
    file_meta.TransferSyntaxUID = pydicom.uid.ExplicitVRLittleEndian

    ds = FileDataset("sample.dcm", {}, file_meta=file_meta, preamble=b"\0" * 128)
    ds.PatientName = "John Doe (Demo)"
    ds.PatientID = "DEMO-102938"
    ds.Modality = "CT"
    ds.Rows = 300
    ds.Columns = 300
    ds.PixelSpacing = [0.5, 0.5]
    ds.BitsAllocated = 16
    ds.PixelRepresentation = 0

    y, x = np.ogrid[:300, :300]
    mask = (x - 150)**2 + (y - 150)**2 <= 80**2
    
    scan = np.zeros((300, 300), dtype=np.uint16)
    scan[mask] = 800
    ds.PixelData = scan.tobytes()
    return ds

st.set_page_config(page_title="MedVision AI - DICOM Measurement", layout="wide")
st.title("🏥 MedVision AI — Medical Imaging & Measurement Engine")

st.info("ℹ️ Running in **Demo Mode** with a synthetic medical scan.")
dicom_data = generate_sample_dicom()
image_array = dicom_data.pixel_array
spacing_y, spacing_x = dicom_data.PixelSpacing

st.sidebar.header("📋 Patient Metadata")
st.sidebar.write(f"**Patient ID:** {getattr(dicom_data, 'PatientID', 'Demo ID')}")
st.sidebar.write(f"**Modality:** {getattr(dicom_data, 'Modality', 'CT Scan')}")

col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("📏 Measurement Controls")
    x1 = st.slider("Point A - X", 0, 299, 70)
    y1 = st.slider("Point A - Y", 0, 299, 150)
    x2 = st.slider("Point B - X", 0, 299, 230)
    y2 = st.slider("Point B - Y", 0, 299, 150)

    distance_mm = np.sqrt(((x2 - x1) * spacing_x)**2 + ((y2 - y1) * spacing_y)**2)
    st.success(f"**Calculated Distance:** {distance_mm:.2f} mm")

with col2:
    st.subheader("🖼️ CT Scan View")
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.imshow(image_array, cmap="gray")
    ax.plot([x1, x2], [y1, y2], color="cyan", linewidth=3, marker="o")
    ax.text((x1 + x2) / 2, (y1 + y2) / 2 - 10, f"{distance_mm:.1f} mm", color="yellow", fontsize=12, fontweight="bold")
    ax.axis("off")
    st.pyplot(fig)
