from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from agent import TextToSQLAgent
from helpers.create_dataframe import CreateDataFrame
from helpers.extract_content_from_response import ExtractContent
import os
import uuid

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_agent = None

def get_agent() -> TextToSQLAgent:

    global _agent
    if _agent is None:
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY environment variable not set")
        _agent = TextToSQLAgent(gemini_api_key=api_key, use_cache=True)
    return _agent


class QueryRequest(BaseModel):
    query: str 
    session_id: str 
    

class QueryResponse(BaseModel):
    session_id: str
    query: str
    output: str
    success: bool

@app.get("/")
def root():
    return {
        "service": "Text-to-SQL API",
        "status": "running",
        "endpoint": "/query"
    }


@app.post("/get_sql_query", response_model=QueryResponse)
def query(request: QueryRequest):
    try:
        agent = get_agent()
        session_id = request.seion_id
        output=agent.query(request.query, session_id)
        return QueryResponse(
            session_id=session_id,
            query=request.query,
            output=output or "Query executed successfully",
            success=True
        )
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query failed: {str(e)}")


@app.post("/get_data_from_query")
def get_dashboard(request: QueryRequest):
    try:

        # invoke agent for sql query response
        agent = get_agent()
        llm_response=agent.query(request.query, request.session_id)

        # extract sql query and explanation
        extract_content_obj=ExtractContent(llm_response)
        sql_response=extract_content_obj.get_sql_query()

        # extract data in json format
        df_obj = CreateDataFrame(sql_response)
        data = df_obj.df.to_dict(orient="records")

        return {
            "query": request.query,
            "response": llm_response,
            "row_count": len(data),
            "data": data
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate data: {str(e)}")




if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)