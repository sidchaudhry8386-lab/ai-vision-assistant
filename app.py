import streamlit as st
from openai import OpenAI
from PIL import Image
import base64
import io
import csv
from datetime import datetime

client = OpenAI(
    api_key=st.secrets["OPENAI_API_KEY"]
)
st.set_page_config(
    page_title="AI Vision Assistant",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 AI Vision Assistant")


# Upload image
uploaded_image = st.file_uploader(
    "Upload an image (optional)",
    type=["png", "jpg", "jpeg"]
)

question = st.text_input("Ask a question about the image or anything else")

def image_to_base64(image_file):
    image = Image.open(image_file)
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode()

if st.button("Get Answer"):
    if question.strip() == "":
        st.warning("Please type a question")
    else:
        content = []

        # Add text
        content.append({
            "type": "text",
            "text": question
        })

        # Add image if uploaded
        if uploaded_image is not None:
            image_base64 = image_to_base64(uploaded_image)
            content.append({
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/png;base64,{image_base64}"
                }
            })

        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[
                {
                    "role": "user",
                    "content": content
                }
            ]
        )

        answer = response.choices[0].message.content
        st.success(answer)

        feedback = st.radio(
            "Was this answer helpful?",
            ["👍 Yes", "👎 No"]
        )

        if st.button("Submit Feedback"):
            with open("feedback.csv", "a", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow([
                    datetime.now(),
                    question,
                    "Image uploaded" if uploaded_image else "No image",
                    answer,
                    feedback
                ])
            st.info("Feedback saved")
st.divider()
st.subheader("📊 User Feedback Dashboard")

try:
    import pandas as pd

    data = pd.read_csv("feedback.csv")

    st.write("Total interactions:", len(data))
    st.bar_chart(data["feedback"].value_counts())

except Exception:
    st.info("No feedback data yet")
