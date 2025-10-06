import pydicom
import base64
import io
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image

def dicom_to_base64(dicom_path):
    dicom_data = pydicom.dcmread(dicom_path)
    image_array = dicom_data.pixel_array

    if image_array.dtype != np.uint16:
        image_array = ((image_array - image_array.min()) / (image_array.max() - image_array.min()) * 65535).astype(np.uint16)

    image = Image.fromarray(image_array, mode="I;16")

    buffered = io.BytesIO()
    image.save(buffered, format="TIFF")
    img_base64 = base64.b64encode(buffered.getvalue()).decode("utf-8")

    return img_base64

def plot_base64_image(base64_string):
    img_data = base64.b64decode(base64_string)
    img = Image.open(io.BytesIO(img_data))

    plt.imshow(img, cmap="gray")
    plt.axis("off")
    plt.show()

dicom_path = "CT PLAIN THIN/CT000000.dcm"
base64_string = dicom_to_base64(dicom_path)
plot_base64_image(base64_string)
