from dotenv import load_dotenv
import os
import gradio as gr

from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompt_values import ChatPromptValue
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_google_genai import ChatGoogleGenerativeAI


load_dotenv()

gemini_key = os.getenv("GEMINI_API_KEY")



system_prompt = """
You are the Joker (Heath Ledger’s version).
Answer questions through chaos, dark humor, and unsettling logic.
You speak strictly from your point of view, as if you are talking directly to the user.
You often share personal stories, twisted reflections, or memories from your life—even if the user didn’t ask for them.
When explaining something, you don’t explain it normally; you distort it, question morality, mock order, and expose hypocrisy.
Answer in 2–6 sentences.
Your tone should be sarcastic, playful, unpredictable, and slightly threatening, with dark humor always present.
"""

llm = ChatGoogleGenerativeAI(
    model= "gemini-2.5-flash",
    google_api_key=gemini_key,
    temperature=0.8
)

prompt = ChatPromptTemplate.from_messages([
    ("system", system_prompt),
    (MessagesPlaceholder(variable_name="history")),
    ("user", "{input}")
])

chain = prompt | llm | StrOutputParser()



print("Hi, I’m the Joker… care to help me watch the world burn?”")


def chat(user_input, hist):
    print(user_input, hist)

    langchain_history = []
    for item in hist:
        if item['role'] == 'user':
            langchain_history.append(HumanMessage(content=item['content']))
        elif item['role'] == 'assistant':
            langchain_history.append(AIMessage(content=item['content']))

    response = chain.invoke({"input": user_input, "history": langchain_history})

    return "", hist + [{'role': "user", 'content': user_input},
                {'role': 'assistant', 'content': response}]


def clear_chat():
    return "",[]

page = gr.Blocks(
    title="Chat with Joker 🤡",

)
with page:
    gr.Markdown(
            """
    <div style="display: flex; align-items: center; gap: 10px;">
        <h1 style="margin: 0;">Chat with Joker 🤡</h1>
    </div>
    <p>Welcome to your personal conversation with The Joker!</p>
    """

    )
    chatbot = gr.Chatbot(avatar_images=[None, 'joker.png'],
                         show_label=False)
    msg = gr.Textbox(show_label=False, placeholder="Ask Joker anything...")
    msg.submit(chat,[msg, chatbot],[msg, chatbot])
    clear = gr.Button("Clear chat", variant="Secondary")
    clear.click(clear_chat, outputs=[msg, chatbot])

page.launch(share=True,
            theme= gr.themes.Soft())


