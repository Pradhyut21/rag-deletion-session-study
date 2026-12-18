import json,torch
from sentence_transformers import SentenceTransformer
torch.set_num_threads(2)
qs=open('new.txt').read().splitlines()
texts=['The dispatch code for Orchid is VQ71X.', 'The dispatch code for Maple is PN28Y.', 'The dispatch code for Juniper is RB39T.']+open('old.txt').read().splitlines()+qs+[q.replace('Orchid','Birch') for q in qs]
model=SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2',local_files_only=True,device='cpu')
json.dump(dict(zip(texts,model.encode(texts).tolist())),open('vectors.json','w'))

