import streamlit as st
import pandas as pd
from wordcloud import WordCloud, STOPWORDS
import matplotlib.pyplot as plt
import PyPDF2
from docx import Document
import base64
from io import BytesIO

# ------------------------------
# File reading functions
# ------------------------------
def read_txt(file):
    return file.getvalue().decode("utf-8")

def read_docx(file):
    doc = Document(file)
    return " ".join([para.text for para in doc.paragraphs])

def read_pdf(file):
    pdf = PyPDF2.PdfReader(file)
    return " ".join([page.extract_text() for page in pdf.pages if page.extract_text()])

# ------------------------------
# Stopword filtering
# ------------------------------
def filter_stopwords(text, additional_stopwords=[]):
    words = text.split()
    all_stopwords = STOPWORDS.union(set(additional_stopwords))
    filtered_words = [word for word in words if word.lower() not in all_stopwords]
    return " ".join(filtered_words)

# ------------------------------
# Download helper functions
# ------------------------------
def get_image_download_link(buffered, format_):
    image_base64 = base64.b64encode(buffered.getvalue()).decode()
    return f'<a href="data:image/{format_};base64,{image_base64}" download="wordcloud.{format_}">📥 Download Word Cloud as {format_.upper()}</a>'

def get_table_download_link(df, filename, file_label):
    csv = df.to_csv(index=False)
    b64 = base64.b64encode(csv.encode()).decode()
    return f'<a href="data:file/csv;base64,{b64}" download="{filename}">📊 {file_label}</a>'

# ------------------------------
# Streamlit App UI
# ------------------------------
st.title("☁️ Word Cloud Generator")
st.markdown("Upload a **TXT**, **PDF**, or **DOCX** file to generate an interactive word cloud and frequency table.")

uploaded_file = st.file_uploader("📁 Choose a file", type=["txt", "pdf", "docx"])

if uploaded_file:
    file_details = {
        "File Name": uploaded_file.name,
        "File Type": uploaded_file.type,
        "File Size (KB)": round(uploaded_file.size / 1024, 2)
    }
    st.write(file_details)

    # ------------------------------
    # File reading
    # ------------------------------
    if uploaded_file.type == "text/plain":
        text = read_txt(uploaded_file)
    elif uploaded_file.type == "application/pdf":
        text = read_pdf(uploaded_file)
    elif uploaded_file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
        text = read_docx(uploaded_file)
    else:
        st.error("❌ Unsupported file type. Please upload a TXT, PDF, or DOCX file.")
        st.stop()

    # ------------------------------
    # Sidebar Settings
    # ------------------------------
    st.sidebar.header("⚙️ Settings")

    use_standard_stopwords = st.sidebar.checkbox("Use standard stopwords", True)
    word_list = text.split()
    word_count_raw = pd.DataFrame({'Word': word_list}).groupby('Word').size().reset_index(name='Count').sort_values('Count', ascending=False)
    top_words = word_count_raw['Word'].head(50).tolist()
    additional_stopwords = st.sidebar.multiselect("Add custom stopwords:", sorted(top_words))

    # Stopword handling
    if use_standard_stopwords:
        all_stopwords = STOPWORDS.union(set(additional_stopwords))
    else:
        all_stopwords = set(additional_stopwords)

    filtered_text = filter_stopwords(text, all_stopwords)

    # ------------------------------
    # Word Cloud Generation
    # ------------------------------
    if filtered_text.strip():
        width = st.sidebar.slider("Word Cloud Width (px)", 400, 2000, 1200, 50)
        height = st.sidebar.slider("Word Cloud Height (px)", 200, 2000, 800, 50)
        background_color = st.sidebar.color_picker("Background Color", "#ffffff")

        st.subheader("🎨 Generated Word Cloud")

        # Create word cloud
        fig, ax = plt.subplots(figsize=(width/100, height/100))
        wordcloud_img = WordCloud(
            width=width,
            height=height,
            background_color=background_color,
            max_words=200,
            contour_width=3,
            contour_color='steelblue'
        ).generate(filtered_text)

        ax.imshow(wordcloud_img, interpolation='bilinear')
        ax.axis('off')
        st.pyplot(fig)

        # ------------------------------
        # Download Options
        # ------------------------------
        format_ = st.selectbox("💾 Select format to download", ["png", "jpeg", "svg", "pdf"])
        resolution = st.slider("🖼️ Image resolution (DPI)", 100, 600, 300, 50)

        if st.button(f"Save Word Cloud as {format_.upper()}"):
            buffered = BytesIO()
            fig.savefig(buffered, format=format_, dpi=resolution, bbox_inches='tight')
            st.markdown(get_image_download_link(buffered, format_), unsafe_allow_html=True)

        # ------------------------------
        # Word Count Table
        # ------------------------------
        st.subheader("📋 Word Frequency Table")
        words = filtered_text.split()
        word_count = pd.DataFrame({'Word': words}).groupby('Word').size().reset_index(name='Count').sort_values('Count', ascending=False)
        st.dataframe(word_count, use_container_width=True)

        if st.button('📥 Download Word Frequency Table (CSV)'):
            st.markdown(get_table_download_link(word_count, "word_count.csv", "Download CSV"), unsafe_allow_html=True)

    # ------------------------------
    # Sidebar Footer
    # ------------------------------
    st.sidebar.markdown("---")   
    st.sidebar.markdown("👨‍💻 Created by [Dr. Mohd Rashid](https://github.com/mohdrashid09)")
    st.sidebar.markdown("📧 [Email Me](mailto:mohd.rashidbpl@gmail.com)")
