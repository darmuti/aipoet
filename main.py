import logging
import os

import streamlit as st
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from openai import APIError


logger = logging.getLogger(__name__)

load_dotenv()
st.set_page_config(page_title="인공지능 시인", page_icon="✒️")
st.title("인공지능 시인")
st.write("주제를 입력하면 한국어 시를 써 드립니다.")

with st.form("poem"):
    subject = st.text_input("시의 주제", max_chars=200, placeholder="예: 첫눈이 내리는 밤")
    submitted = st.form_submit_button("시 작성", type="primary")

if submitted:
    st.session_state.pop("poem", None)
    topic = subject.strip()
    if not topic:
        st.warning("시의 주제를 입력해 주세요.")
    elif not os.getenv("OPENAI_API_KEY"):
        st.error("시를 쓰려면 배포 설정에 OpenAI API 키가 필요합니다.")
    else:
        try:
            with st.spinner("시 작성 중…"):
                model = ChatOpenAI(model="gpt-4o-mini", timeout=30, max_retries=1)
                response = model.invoke([
                    ("system", "사용자가 보내는 주제를 바탕으로 짧은 한국어 시를 쓰세요. 제목과 시 본문만 출력하세요."),
                    ("human", topic),
                ])
            st.session_state["poem"] = response.content
        except APIError as error:
            logger.warning(
                "Poem generation failed (%s, status=%s, code=%s)",
                type(error).__name__,
                getattr(error, "status_code", None),
                error.code,
            )
            st.error("시를 생성하지 못했습니다. 잠시 후 다시 시도해 주세요.")

if "poem" in st.session_state:
    st.text(st.session_state["poem"])
