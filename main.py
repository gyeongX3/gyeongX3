from fastapi import FastAPI
from faq_service import load_data, get_most_fnq_type, get_similar_fnq
import glob

app = FastAPI()

file_path = glob.glob('fnq_csv/*.csv')[0]
df = load_data(file_path)
similar_result = get_similar_fnq(df)

@app.get('/faq')
def faq():
    return get_most_fnq_type(df).to_dict()

@app.get('/similar')
def similar_faq():
    return similar_result