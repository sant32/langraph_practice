import streamlit as st
from langgraph_database_backend import chatbot, retrive_all_threads
from langchain_core.messages import HumanMessage
import uuid

def generate_thread_id():
    thread_id = uuid.uuid4()
    return thread_id


def reset_chat():
    thread_id = generate_thread_id()
    st.session_state['thread_id'] = thread_id
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history'] = []


def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)
        

def load_conversation(thread_id):
    state =  chatbot.get_state(config={'configurable': {'thread_id': thread_id}})
    return state.values.get('message', [])


if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []


if 'thread_id' not in st.session_state: 
    st.session_state['thread_id'] = generate_thread_id()


if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = retrive_all_threads()

add_thread(st.session_state['thread_id'])



st.sidebar.title("Langgraph Chatbot")

if st.sidebar.button('New Chat'):
    reset_chat()
    

st.header("My converstions")

for thread_id in st.session_state['chat_threads'][::-1]:
    if st.sidebar.button(str(thread_id)):
        st.session_state['thread_id'] = thread_id
        message = load_conversation(thread_id)

        temp_message_dict = []

        for mess in message:
            if isinstance(mess, HumanMessage):
                role='user'
            else:
                role='assistant'
            temp_message_dict.append({'role': role, 'content': mess.content})
    
        st.session_state['message_history'] = temp_message_dict






for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])


user_input = st.chat_input('Type here')

if user_input:

    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.text(user_input)


    CONFIG = {'configurable': {'thread_id': st.session_state['thread_id']}}

    # st.session_state['message_history'].append({'role': 'assistant', 'content': user_input}) 
    with st.chat_message('assistant'):
       
        ai_message = st.write_stream(
           message_chunk.content for message_chunk, metadata in chatbot.stream(
               {'message': [HumanMessage(content=user_input)]},
               config=CONFIG,
               stream_mode='messages'
           )
       )
        
    st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message}) 