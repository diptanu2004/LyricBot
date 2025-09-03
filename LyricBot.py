import asyncio

try:
    asyncio.get_running_loop()
except RuntimeError:
    asyncio.set_event_loop(asyncio.new_event_loop())
import streamlit as st
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from dotenv import load_dotenv
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import PydanticOutputParser, StrOutputParser
from pydantic import BaseModel, Field
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.vectorstores import FAISS
from langchain_core.runnables import RunnableParallel, RunnableLambda, RunnablePassthrough
from langchain.schema import Document
import os
import lyricsgenius

# Load environment variables
load_dotenv()

# Parsers
final_parser = StrOutputParser()

# Fetch lyrics from Genius
def get_lyrics(title: str, artist: str) -> str:
    """
    Fetch lyrics using Genius API via lyricsgenius library.
    """
    try:
        token = os.getenv("GENIUS_API_TOKEN")  # store token in .env
        genius = lyricsgenius.Genius(token, skip_non_songs=True, remove_section_headers=True)
        song = genius.search_song(title, artist)
        if song and song.lyrics:
            return song.lyrics
        else:
            return "Lyrics not found on Genius."
    except Exception as e:
        return f"Error: {str(e)}"

# Pydantic schema for extracting song + artist
class SongDesc(BaseModel):
    song_name: str = Field(description="Name of the song")
    artist_name: str = Field(description="Name of the artist of the song")

parser1 = PydanticOutputParser(pydantic_object=SongDesc)

# Model
model = ChatGoogleGenerativeAI(model='gemini-2.5-flash-lite')

# Prompt for song extraction
song_prompt = PromptTemplate(
    template="From the given query, extract the name of the song the user wants and also find the artist of the song. The query is {query} \n {format_instructions}",
    input_variables=['query'],
    partial_variables={'format_instructions': parser1.get_format_instructions}
)

chain1 = song_prompt | model | parser1

# Streamlit UI
st.title("🎶 LyricBot: Talk to Your Favourite Song")

# Lyrics splitting
def split_lyrics(lyrics):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=100,
        chunk_overlap=20
    )
    return splitter.split_text(lyrics)

# Embedding model
embedding_model = GoogleGenerativeAIEmbeddings(
    model="models/embedding-001"
)

# Format docs
def format_docs(retrieved_docs):
    context_text = "\n\n".join(doc.page_content for doc in retrieved_docs)
    return context_text

# Prompt for retrieval query generation
prompt_for_retrieval = PromptTemplate(
    template="""You are given a set of messages in the form of a chat history that occurred with a chatbot. 
    Your role is to generate a query from those messages within 30 words 
    which can be used to retrieve similar docs from a vector store. 
    Lay emphasis on the last message more and use the previous messages only if needed.
    Messages: \n{messages}""",
    input_variables=['messages']
)

# Final QA prompt
final_prompt = PromptTemplate(
    template='''You are a chatbot who is given the context of a song's lyrics. 
    The user will give you a query and you will respond to it based on the context. 
    If you don't know the answer from the context, politely reply that you couldn’t resolve it. Assume you are 
    the song to which the user is talking and answer in first person    
    
    Context: \n{context} \n 
    Query: \n{query}''',
    input_variables=['context','query']
)

# Session state for messages
if "messages" not in st.session_state:
    st.session_state.messages = [{
        'role': 'assistant',
        'content': '''Hi, I am LyricBot, your AI-powered assistant 
                      with whom you can talk like you are talking to your favourite song. 
                      To get started, write the title of the song you wanna talk to.'''
    }]

history = 'Hi, I am LyricBot, your AI-powered assistant with whom you can talk like you are talking to your favourite song. To get started, write the title of the song you wanna talk to.'
# Display past chat
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
# Chat input
if prompt := st.chat_input("Type here"):
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})
    # This line below was not doing anything useful, can be removed
    # '\n\n'.join([history, prompt])

    # First turn → extract song + artist and build vector DB
    if len(st.session_state.messages) == 2:
        with st.spinner("Finding your song and learning the lyrics..."):
            query = st.session_state.messages[-1]['content']
            response = chain1.invoke(query)
            song_name = response.song_name
            artist_name = response.artist_name

            lyrics = get_lyrics(song_name, artist_name)

            # Process lyrics and build FAISS
            chunks = split_lyrics(lyrics)
            docs = [Document(page_content=chunk) for chunk in chunks]
            vector_store = FAISS.from_documents(docs, embedding_model)

            # Save retriever in session state
            st.session_state.retriever = vector_store.as_retriever(
                search_type="similarity",
                search_kwargs={"k": 5}
            )

        # Update chat with confirmation
        confirmation_message = f"Noted ✅ Now you can chat with the song *{song_name}* by *{artist_name}*."
        st.session_state.messages.append({
            "role": "assistant",
            "content": confirmation_message
        })
        with st.chat_message("assistant"):
            st.markdown(confirmation_message)
            
    # For subsequent queries → use retriever
    # CHANGE THIS LINE from 'if' to 'elif'
    elif "retriever" in st.session_state:
        with st.spinner("Thinking..."):
            safe_retriever = st.session_state.retriever
            
            # Note: The retrieval prompt chain part was a bit complex.
            # You can often just use the retriever directly on the last question.
            # Simplified chain for clarity:
            
            rag_chain = (
                {
                    "context": safe_retriever | RunnableLambda(format_docs),
                    "query": RunnablePassthrough(),
                }
                | final_prompt
                | model
                | final_parser
            )

            latest_query = st.session_state.messages[-1]["content"]
            response = rag_chain.invoke(latest_query)

            st.session_state.messages.append({"role": "assistant", "content": response})

            with st.chat_message("assistant"):
                st.markdown(response)