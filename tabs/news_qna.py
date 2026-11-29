import streamlit as st
import os
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings  # Open-source embeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate
from langchain.chains import create_retrieval_chain
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import UnstructuredURLLoader  # URL Loader

api_key = os.environ['GROQ_API_TOKEN']

def vector_embedding(url):
    """Fetches content from a URL, processes it, and stores embeddings."""
    # Clear previous vectors to avoid referencing old content
    st.session_state.pop("vectors", None)
    
    if "vectors" not in st.session_state:
        st.session_state.embeddings = HuggingFaceEmbeddings()
        st.session_state.loader = UnstructuredURLLoader(urls=[url])  # Load from URL
        st.session_state.docs = st.session_state.loader.load()
        st.session_state.text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        st.session_state.final_documents = st.session_state.text_splitter.split_documents(st.session_state.docs)
        st.session_state.vectors = FAISS.from_documents(st.session_state.final_documents, st.session_state.embeddings)

def show():
    # Page Title
    st.markdown("<p class='big-font'>🚀 Welcome to Article LookUp</p>", unsafe_allow_html=True)
    st.markdown("<p class='sub-header'>Your AI-Powered Article Q&A System</p>", unsafe_allow_html=True)

    # Custom Styling
    st.markdown("""
        <style>
            /* Main page styling */
            .appview-container { 
                background-color: #0e1117 !important; 
                color: white !important;
            }
            .big-font { font-size: 36px !important; font-weight: bold; }
            .sub-header { font-size: 20px; color: #c0c0c0; }
            .feature-text { font-size: 18px; }
            .highlight { color: #f39c12; font-weight: bold; }
            .stButton>button {
                border-radius: 8px;
                background-color: #f39c12;
                color: black;
                font-size: 18px;
                font-weight: bold;
                padding: 10px;
            }
        </style>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Features Section
    st.markdown("<p class='big-font'>📊 Key Features:</p>", unsafe_allow_html=True)

    features = [
        "📰 <b>Article Q&A</b> - Ask questions and extract information from articles.",
        "🔍 <b>Content Search</b> - Retrieve and analyze key document chunks based on your queries.",
        "⚙️ <b>AI-Powered</b> - Leveraging Llama3 LLM to generate accurate answers."
    ]

    for feature in features:
        st.markdown(f"<p class='feature-text'>{feature}</p>", unsafe_allow_html=True)

    st.markdown("---")

    # Call to Action
    st.markdown("<p class='sub-header'>Get started by entering a URL and asking questions from the document.</p>", unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1])
    with col1:
        url_input = st.text_input("Enter URL for Q&A Source")
    
    with col2:
        question = st.text_input("Enter Your Question from the Document")

    # Creating the button for processing URL & embedding data
    if st.button("Process URL & Embed Data"):
        if url_input:
            vector_embedding(url_input)
            st.write("Ready for QnA")
        else:
            st.warning("Please enter a valid URL")
    
    if question:
        if "vectors" in st.session_state:
            # Initialize Llama3 LLM
            llm = ChatGroq(
                groq_api_key=api_key,
                model_name="Llama3-8b-8192"
            )

            # Define the prompt
            prompt = ChatPromptTemplate.from_template(
                """
                Answer the questions based on the provided context only.
                Provide the most accurate response based on the question.
                <context>
                {context}
                <context>
                Question: {input}
                """
            )

            document_chain = create_stuff_documents_chain(llm, prompt)
            retriever = st.session_state.vectors.as_retriever()
            retrieval_chain = create_retrieval_chain(retriever, document_chain)
            
            response = retrieval_chain.invoke({'input': question})
            st.write(response['answer'])

            # Display similar document chunks
            with st.expander("Document Similarity Search"):
                for i, doc in enumerate(response["context"]):
                    st.write(doc.page_content)
                    st.write("--------------------------------")
        else:
            st.warning("Please process a URL first.")
