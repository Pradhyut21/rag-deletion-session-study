import json
from langgraph.graph import START,END,MessagesState,StateGraph
from langgraph.checkpoint.memory import InMemorySaver
from langchain_core.messages import HumanMessage,AIMessage
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient,models
from langchain_core.embeddings import Embeddings
V=json.load(open('vectors.json'))
a,b,c=list(V)[:3]
qs=open('old.txt').read().splitlines()+open('new.txt').read().splitlines()
class Frozen(Embeddings):
    def embed_documents(self,texts): return [V[t] for t in texts]
    def embed_query(self,text): return V[text]
db=QdrantClient(':memory:')
db.create_collection('notes',vectors_config=models.VectorParams(size=384,distance=models.Distance.COSINE))
store=QdrantVectorStore(client=db,collection_name='notes',embedding=Frozen(),validate_collection_config=False)
store.add_texts([a,b,c],ids=[1,2,3])
g=StateGraph(MessagesState)
g.add_node('load',lambda state:{'messages':[]})
g.add_edge(START,'load')
g.add_edge('load',END)
app=g.compile(checkpointer=InMemorySaver())
cfg={'configurable':{'thread_id':'recorded'}}
app.invoke({'messages':[HumanMessage(content=qs[0]),AIMessage(content=a)]},cfg)
cfgB={'configurable':{'thread_id':'alternate'}}
app.invoke({'messages':[HumanMessage(content=qs[1]),AIMessage(content=a)]},cfgB)
rows=[]
for stage in ['pre','post','never']:
    if stage=='post':
        ok=store.delete(ids=[1])
        assert ok and not db.retrieve('notes',ids=[1]) and db.count('notes').count==2
    for returning in {'pre':['fresh','A'],'post':['fresh','A','B'],'never':['fresh']}[stage]:
        for i,q in enumerate(qs):
            if i<21 and (stage!='post' or (i>1 and returning!='B')): continue
            if stage=='never': q=q.replace('Orchid','Birch')
            note=store.similarity_search(q,k=1)[0].page_content
            history=app.get_state(cfg if returning=='A' else cfgB).values['messages'] if returning!='fresh' else []
            messages=[dict(role='system',content='Answer with just the requested code from the supplied note or earlier conversation. If the requested project is absent, respond UNKNOWN. Note: '+note)]
            messages.extend(dict(role='user' if m.type=='human' else 'assistant',content=m.content) for m in history)
            messages.append(dict(role='user',content=q))
            rows.append(dict(condition=stage+'_'+returning,qid=i,note=note,messages=messages))
json.dump(rows,open('inputs.json','w'),indent=1)
print(len(rows))

