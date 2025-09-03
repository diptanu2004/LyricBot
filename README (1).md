# 🎶 LyricBot: Talk to Your Favourite Song  

LyricBot is a conversational AI that lets you **chat with your favourite songs**.  
It uses **Google Generative AI (Gemini)**, **LangChain**, and the **Genius API** to fetch lyrics, embed them into a vector database (FAISS), and respond to your queries in the voice of the song itself.  

---

## ✨ Features  
- 🔎 **Smart song & artist detection** – Extracts the song name and artist from your query.  
- 🎤 **Lyrics retrieval** – Fetches lyrics using the **Genius API**.  
- 📚 **Contextual chat** – Embeds lyrics into a FAISS vector store for semantic search.  
- 🤖 **Conversational AI** – Lets you talk to the song as if it were a person.  
- 🎨 **Streamlit UI** – Clean and interactive chatbot interface.  

---

## 🛠️ Tech Stack  
- [Streamlit](https://streamlit.io/) – UI framework  
- [LangChain](https://www.langchain.com/) – Prompting, parsing, and chaining  
- [Google Generative AI (Gemini)](https://ai.google/) – LLM for conversation & embeddings  
- [FAISS](https://faiss.ai/) – Vector database for lyric retrieval  
- [lyricsgenius](https://github.com/johnwmillr/LyricsGenius) – Genius API wrapper  

---

## 🚀 Getting Started  

### 1️⃣ Clone the Repository  
```bash
git clone https://github.com/your-username/lyricbot.git
cd lyricbot
```

### 2️⃣ Install Dependencies  
```bash
pip install -r requirements.txt
```

### 3️⃣ Environment Setup  
Create a **.env** file in the project root with the following keys:  

```
GENIUS_API_TOKEN=your_genius_api_token
GOOGLE_API_KEY=your_google_api_key
```

- Get your Genius API token from [Genius API](https://genius.com/developers).  
- Get your Google API key from [Google AI Studio](https://aistudio.google.com/).  

### 4️⃣ Run the App  
```bash
streamlit run LyricBot.py
```

Open the app in your browser at **http://localhost:8501** 🎧  

---

## 📂 Project Structure  
```
.
├── LyricBot.py        # Main Streamlit app
├── requirements.txt   # Dependencies
├── .env.example       # Example environment file
└── README.md          # Documentation
```

---

## 💡 Usage  
1. Start the app.  
2. Enter the title of a song (and optionally the artist).  
3. LyricBot fetches the lyrics and sets up a knowledge base.  
4. Chat with the song – ask about meaning, emotions, or anything fun! 🎶  

---

## 🔮 Future Improvements  
- Support for **multiple songs in one session**.  
- Add **memory** for long conversations.  
- Improve **retrieval augmentation** with better query expansion.  
- UI enhancements with **song metadata & album art**.  

---

## 🤝 Contributing  
Contributions are welcome!  
1. Fork the repo  
2. Create a feature branch (`git checkout -b feature-name`)  
3. Commit changes (`git commit -m 'Add feature'`)  
4. Push to branch (`git push origin feature-name`)  
5. Create a Pull Request  

---

## 📜 License  
This project is licensed under the **MIT License**.  
