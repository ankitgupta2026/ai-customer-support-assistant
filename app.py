import os, requests, streamlit as st
API=os.getenv('API_URL','http://127.0.0.1:8000')
st.set_page_config(page_title='AI Customer Support',page_icon='🤖',layout='wide')
st.title('AI Customer Support Assistant')
st.caption('FastAPI • Gemini • RAG • SQLite | Ankit Gupta')
st.warning('Local demonstration only. Use fictional customer information.')
name=st.sidebar.text_input('Customer name','Demo Customer')
if 'messages' not in st.session_state:st.session_state.messages=[]
if st.sidebar.button('Clear chat'):st.session_state.messages=[]
chat,admin=st.tabs(['Customer chat','Demo ticket dashboard'])
with chat:
    for m in st.session_state.messages:
        with st.chat_message(m['role']):st.write(m['content'])
    if question:=st.chat_input('How can we help?'):
        st.session_state.messages.append({'role':'user','content':question})
        with st.chat_message('user'):st.write(question)
        with st.chat_message('assistant'),st.spinner('Processing...'):
            try:
                r=requests.post(API+'/chat',json={'name':name,'question':question},timeout=180);r.raise_for_status();d=r.json()
                answer=d['answer']
                if d['ticket_created']:answer+=f"\n\nTicket #{d['ticket_id']} created | Priority: {d['priority']}"
                st.write(answer);st.session_state.messages.append({'role':'assistant','content':answer})
                with st.expander('Retrieved sources'):st.json(d['sources'])
            except requests.RequestException:st.error('Backend unavailable or request failed. Check terminal logs.')
with admin:
    try:
        r=requests.get(API+'/tickets',timeout=10);r.raise_for_status();tickets=r.json()
        a,b,c=st.columns(3);a.metric('Total',len(tickets));b.metric('Open',sum(t['status']=='Open' for t in tickets));c.metric('High priority',sum(t['priority']=='High' for t in tickets))
        st.dataframe(tickets)
        if tickets:
            tid=st.selectbox('Ticket ID',[t['id'] for t in tickets]);status=st.selectbox('Status',['Open','Pending','Resolved'])
            if st.button('Update status'):
                r=requests.patch(f'{API}/tickets/{tid}',json={'status':status},timeout=10);r.raise_for_status();st.rerun()
    except requests.RequestException:st.info('Start the FastAPI backend first.')
