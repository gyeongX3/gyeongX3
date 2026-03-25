# FAQ 추천 시스템 공부 노트

## 오늘 만든 것
- TF-IDF + 코사인 유사도 기반 유사 문의 추천 API (Python FastAPI)
- Spring Legacy 연동 (RestTemplate)
- Docker 이미지 준비

---

## faq_service.py 핵심 개념

### load_data
- CSV 파일 불러오기
- `dropna()` : NaN(빈 값) 제거
- `drop_duplicates(subset='문의내용')` : 중복 문의내용 제거
- `reset_index(drop=True)` : 인덱스 재정렬

### get_most_fnq_type
- `value_counts().head(n)` : 가장 많이 나온 값 상위 n개

### get_similar_fnq
- **TF-IDF** : 단어 중요도 수치화 (TF: 문서 내 빈도, IDF: 전체 문서에서 희귀도)
- **코사인 유사도** : 두 벡터가 얼마나 같은 방향인지 (1.0 = 완전 동일, 0.0 = 무관)
- `sort_values(ascending=False)` : 내림차순 정렬 (유사도 높은 순)
- `iloc[1:4]` : 자기 자신(0번) 제외하고 유사한 문의 3개 추출
  - Python 슬라이싱은 끝 숫자 미포함! `iloc[1:4]` = 1, 2, 3번 → 3개

```python
import pandas as pd
import glob
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def load_data(file_path):
    df = pd.read_csv(file_path, encoding='utf-8-sig', skiprows=1)
    df.columns = ['번호', 'c1', 'c2', '전화번호', 'c3', '문의자유형', '문의유형', '문의내용', '문의처리', 'c4', 'c5', 'c6', 'c7']
    df = df[['번호', '문의자유형', '문의유형', '문의내용', '문의처리']]
    df = df.dropna().reset_index(drop=True).drop_duplicates(subset='문의내용')
    return df

def get_most_fnq_type(df, top_n=3):
    return df['문의유형'].value_counts().head(top_n)

def get_similar_fnq(df):
    tfidf = TfidfVectorizer()
    tfidf_matrix = tfidf.fit_transform(df['문의내용'])
    cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)
    cosine_sim = pd.DataFrame(cosine_sim, index=df['문의내용'], columns=df['문의내용'])
    result = {}

    for fnq in cosine_sim:
        similar = cosine_sim[fnq].sort_values(ascending=False)
        result[fnq] = similar.iloc[1:4]
    return result
```

---

## main.py (FastAPI 서버)

```python
from fastapi import FastAPI
from faq_service import load_data, get_most_fnq_type, get_similar_fnq
import glob

app = FastAPI()

file_path = glob.glob('fnq_csv/*.csv')[0]  # 폴더 안 CSV 자동 탐색
df = load_data(file_path)
similar_result = get_similar_fnq(df)  # 서버 시작 시 한 번만 계산!

@app.get('/faq')
def faq():
    return get_most_fnq_type(df).to_dict()

@app.get('/similar')
def similar_faq():
    return similar_result
```

### 포인트
- `similar_result`는 서버 시작 시 한 번만 계산 → 요청마다 재계산하면 느림!
- `glob.glob('fnq_csv/*.csv')[0]` : CSV 파일명 바껴도 자동으로 찾음

### 실행
```
uvicorn main:app --reload
```

---

## Dockerfile

```dockerfile
FROM python:3.9
WORKDIR /app
COPY . .
RUN pip install fastapi uvicorn pandas scikit-learn
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

- `FROM` : 기반 환경
- `WORKDIR` : 컨테이너 내 작업 폴더
- `COPY . .` : 현재 폴더 → 컨테이너로 복사
- `CMD` : 컨테이너 실행 시 자동으로 서버 시작
- `--host 0.0.0.0` : 외부에서도 접근 가능

### 빌드 & 실행
```
docker build -t faq-service .
docker run -p 8000:8000 faq-service
```

---

## Spring Legacy 연동 (RestTemplate)

### context-common.xml
```xml
<bean id="restTemplate" class="org.springframework.web.client.RestTemplate">
    <property name="messageConverters">
        <list>
            <bean class="org.springframework.http.converter.StringHttpMessageConverter">
                <constructor-arg value="UTF-8"/>
            </bean>
        </list>
    </property>
</bean>
```
- UTF-8 설정 필수! 안 하면 한글 깨짐

### Service
```java
@Service
public class fnqSimilarFestApiService {

    @Autowired
    private RestTemplate restTemplate;

    private static final String FAQ_API_URL = "http://localhost:8000";

    public String getMostFnqType() {
        return restTemplate.getForObject(FAQ_API_URL + "/faq", String.class);
    }

    public String getSimilarFnq() {
        return restTemplate.getForObject(FAQ_API_URL + "/similar", String.class);
    }
}
```

---

## 다음에 할 것 (집에서!)
- 공개 데이터(공공데이터포털 민원 데이터 등)로 포트폴리오용 따로 만들기
- 사용자가 질문 입력하면 유사한 FAQ 추천하는 검색 기능 추가
- KoBERT 같은 한국어 모델로 업그레이드
