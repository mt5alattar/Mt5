import streamlit as st
import os
from openai import OpenAI
import tempfile

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

st.set_page_config(
    page_title="تحويل الصوت إلى نص وترجمة",
    page_icon="🎤",
    layout="wide"
)

st.title("🎤 تحويل الصوت إلى نص مع الترجمة")
st.markdown("### ارفع ملف صوتي للحصول على النص المفرغ والترجمة")

col1, col2 = st.columns([1, 1])

with col1:
    st.markdown("#### 📁 رفع الملف الصوتي")
    uploaded_file = st.file_uploader(
        "اختر ملفاً صوتياً",
        type=["mp3", "mp4", "mpeg", "mpga", "m4a", "wav", "webm"],
        help="الصيغ المدعومة: MP3, MP4, M4A, WAV, WebM"
    )
    
    language = st.selectbox(
        "اللغة الأصلية للصوت",
        options=["ar", "en"],
        format_func=lambda x: "العربية" if x == "ar" else "English",
        help="اختر لغة الملف الصوتي"
    )

with col2:
    st.markdown("#### 🌐 خيارات الترجمة")
    translate = st.checkbox("ترجمة النص", value=True)
    
    if translate:
        target_lang = st.selectbox(
            "ترجمة إلى",
            options=["ar", "en"],
            format_func=lambda x: "العربية" if x == "ar" else "English",
            index=1 if language == "ar" else 0,
            help="اختر اللغة المستهدفة للترجمة"
        )

if uploaded_file is not None:
    st.markdown("---")
    
    file_size_mb = uploaded_file.size / (1024 * 1024)
    st.info(f"📊 حجم الملف: {file_size_mb:.2f} ميجابايت")
    
    if st.button("🚀 ابدأ التفريغ والترجمة", type="primary", use_container_width=True):
        with st.spinner("⏳ جاري معالجة الملف الصوتي..."):
            try:
                with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded_file.name)[1]) as tmp_file:
                    tmp_file.write(uploaded_file.read())
                    tmp_file_path = tmp_file.name
                
                with st.spinner("🎧 جاري تحويل الصوت إلى نص..."):
                    with open(tmp_file_path, "rb") as audio_file:
                        transcript = client.audio.transcriptions.create(
                            model="whisper-1",
                            file=audio_file,
                            language=language,
                            response_format="text"
                        )
                
                os.unlink(tmp_file_path)
                
                st.success("✅ تم التفريغ بنجاح!")
                
                st.markdown("### 📝 النص المفرغ")
                st.text_area(
                    "النص الأصلي",
                    value=transcript,
                    height=200,
                    label_visibility="collapsed"
                )
                
                col_download1, col_download2 = st.columns(2)
                with col_download1:
                    st.download_button(
                        label="⬇️ تحميل النص الأصلي",
                        data=transcript,
                        file_name=f"transcript_{uploaded_file.name}.txt",
                        mime="text/plain"
                    )
                
                if translate and 'target_lang' in locals() and language != target_lang:
                    with st.spinner("🌐 جاري الترجمة..."):
                        target_lang_name = "العربية" if target_lang == "ar" else "English"
                        
                        completion = client.chat.completions.create(
                            model="gpt-4o-mini",
                            messages=[
                                {
                                    "role": "system",
                                    "content": f"You are a professional translator. Translate the following text to {target_lang_name}. Maintain the original meaning and context. Only provide the translation without any additional comments or explanations."
                                },
                                {
                                    "role": "user",
                                    "content": transcript
                                }
                            ],
                            temperature=0.3
                        )
                        
                        translated_text = completion.choices[0].message.content
                    
                    st.success("✅ تمت الترجمة بنجاح!")
                    
                    st.markdown(f"### 🌍 الترجمة إلى {target_lang_name}")
                    st.text_area(
                        "النص المترجم",
                        value=translated_text,
                        height=200,
                        label_visibility="collapsed"
                    )
                    
                    with col_download2:
                        st.download_button(
                            label="⬇️ تحميل الترجمة",
                            data=translated_text,
                            file_name=f"translation_{uploaded_file.name}.txt",
                            mime="text/plain"
                        )
                
            except Exception as e:
                st.error(f"❌ حدث خطأ: {str(e)}")
                if 'tmp_file_path' in locals() and os.path.exists(tmp_file_path):
                    os.unlink(tmp_file_path)

st.markdown("---")
st.markdown("""
### ℹ️ معلومات عن التطبيق
- **الدقة**: يستخدم نموذج Whisper من OpenAI للحصول على دقة عالية في التفريغ
- **الترجمة**: يستخدم GPT-4 لترجمة احترافية ودقيقة
- **اللغات المدعومة**: العربية والإنجليزية
- **حجم الملف**: يدعم ملفات حتى 25 ميجابايت
- **الصيغ**: MP3, MP4, M4A, WAV, WebM
""")
